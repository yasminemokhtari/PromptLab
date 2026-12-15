import os
import re
from pathlib import Path

import chromadb
import streamlit as st
from dotenv import load_dotenv
from google import genai
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent.parent

DB_DIR = BASE_DIR / "vector_db" / "pdf_only_prompt_engineering_e5_v1"
COLLECTION_NAME = "prompt_engineering_pdf_only_v1"

MODEL_NAME = "intfloat/multilingual-e5-base"
GEMINI_MODEL = "gemini-3.8-flash"

EXPECTED_COUNT = 72
DENSE_CANDIDATE_K = 15
BM25_CANDIDATE_K = 15
TOP_K = 5
RRF_K = 60


def tokenize(text):
    """Tokenisation simple compatible avec les textes français et anglais."""
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


def initialize_rag():

    load_dotenv(BASE_DIR / ".env")

    try:
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        api_key = None

    if not api_key:
        api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY introuvable. "
            "Vérifie ton fichier .env."
        )

    client = chromadb.PersistentClient(path=str(DB_DIR))

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    count = collection.count()

    if count != EXPECTED_COUNT:
        raise ValueError(
            f"{EXPECTED_COUNT} chunks attendus, {count} trouvés."
        )

    print("Chargement des chunks pour BM25...")

    corpus_data = collection.get(
        include=["documents", "metadatas"]
    )

    chunk_ids = corpus_data["ids"]
    documents = corpus_data["documents"]
    metadatas = corpus_data["metadatas"]

    if not documents or len(documents) != EXPECTED_COUNT:
        raise ValueError(
            "Impossible de charger les 72 documents PDF depuis ChromaDB."
        )

    if len(chunk_ids) != len(set(chunk_ids)):
        raise ValueError("Des identifiants de chunks sont dupliqués.")

    tokenized_corpus = [
        tokenize(document or "")
        for document in documents
    ]

    bm25 = BM25Okapi(tokenized_corpus)

    chunks_by_id = {
        chunk_id: {
            "document": document,
            "metadata": metadata or {}
        }
        for chunk_id, document, metadata
        in zip(chunk_ids, documents, metadatas)
    }

    import torch

    device = (
        "mps"
        if torch.backends.mps.is_available()
        else "cpu"
    )

    embedding_model = SentenceTransformer(
        MODEL_NAME,
        device=device
    )

    gemini_client = genai.Client(api_key=api_key)

    print(f"RAG PDF-only V1 initialisé : {count} chunks.")
    print(f"BM25 initialisé sur {len(tokenized_corpus)} documents.")
    print(f"Modèle E5 chargé sur : {device}")

    return {
        "collection": collection,
        "embedding_model": embedding_model,
        "gemini_client": gemini_client,
        "bm25": bm25,
        "chunk_ids": chunk_ids,
        "chunks_by_id": chunks_by_id,
    }


def format_source(
    rank,
    chunk_id,
    document,
    metadata,
    rrf_score,
    dense_rank=None,
    bm25_rank=None,
    dense_distance=None,
    bm25_score=None,
):

    source_type = metadata.get("source_type", "unknown")

    source = {
        "rank": rank,
        "chunk_id": chunk_id,
        "source_type": source_type,
        "source": metadata.get("source", "Source inconnue"),
        "section": metadata.get("section", "Section non renseignée"),
        "subsection": metadata.get("subsection", ""),
        "language": metadata.get("language", "unknown"),
        "content_type": metadata.get("content_type", "unknown"),
        "rrf_score": rrf_score,
        "dense_rank": dense_rank,
        "bm25_rank": bm25_rank,
        "dense_distance": dense_distance,
        "bm25_score": bm25_score,
        "similarity": (
            1.0 - dense_distance
            if dense_distance is not None
            else None
        ),
        "text": document,
    }

    if source_type == "pdf":
        source["page_start"] = metadata.get("page_start")
        source["page_end"] = metadata.get("page_end")

    elif source_type == "youtube":
        source["video_id"] = metadata.get("video_id")
        source["video_url"] = metadata.get("video_url")
        source["start"] = metadata.get(
            "start",
            metadata.get("location_start", 0)
        )
        source["end"] = metadata.get(
            "end",
            metadata.get("location_end", 0)
        )

    return source


def reciprocal_rank_fusion(dense_ids, bm25_ids):

    scores = {}
    dense_ranks = {}
    bm25_ranks = {}

    for rank, chunk_id in enumerate(dense_ids, start=1):
        scores[chunk_id] = (
            scores.get(chunk_id, 0.0)
            + 1.0 / (RRF_K + rank)
        )
        dense_ranks[chunk_id] = rank

    for rank, chunk_id in enumerate(bm25_ids, start=1):
        scores[chunk_id] = (
            scores.get(chunk_id, 0.0)
            + 1.0 / (RRF_K + rank)
        )
        bm25_ranks[chunk_id] = rank

    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    return ranked_ids, scores, dense_ranks, bm25_ranks


def answer_question(question, resources):

    question = question.strip()

    if not question:
        raise ValueError("La question ne peut pas être vide.")

    embedding_model = resources["embedding_model"]
    collection = resources["collection"]
    gemini_client = resources["gemini_client"]
    bm25 = resources["bm25"]
    chunk_ids = resources["chunk_ids"]
    chunks_by_id = resources["chunks_by_id"]

    # 1. Recherche dense E5

    query_embedding = embedding_model.encode(
        ["query: " + question],
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    dense_results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=min(DENSE_CANDIDATE_K, len(chunk_ids)),
        include=["distances"]
    )

    dense_ids = dense_results["ids"][0]
    dense_distances = dense_results["distances"][0]

    dense_distance_by_id = dict(
        zip(dense_ids, dense_distances)
    )

    # 2. Recherche lexicale BM25

    tokenized_question = tokenize(question)

    if not tokenized_question:
        raise ValueError(
            "La question ne contient aucun terme exploitable."
        )

    bm25_scores = bm25.get_scores(tokenized_question)

    ranked_bm25_indices = sorted(
        range(len(bm25_scores)),
        key=lambda i: bm25_scores[i],
        reverse=True
    )

    bm25_indices = ranked_bm25_indices[:BM25_CANDIDATE_K]

    bm25_ids = [
        chunk_ids[i]
        for i in bm25_indices
    ]

    bm25_score_by_id = {
        chunk_ids[i]: float(bm25_scores[i])
        for i in bm25_indices
    }

    # 3. Fusion RRF

    ranked_ids, rrf_scores, dense_ranks, bm25_ranks = (
        reciprocal_rank_fusion(dense_ids, bm25_ids)
    )

    selected_ids = ranked_ids[:TOP_K]

    if not selected_ids:
        raise ValueError("Aucun passage documentaire trouvé.")

    # 4. Préparation des sources et du contexte

    sources = []
    context_parts = []

    for rank, chunk_id in enumerate(selected_ids, start=1):

        chunk = chunks_by_id[chunk_id]

        document = chunk["document"]
        metadata = chunk["metadata"]

        source = format_source(
            rank=rank,
            chunk_id=chunk_id,
            document=document,
            metadata=metadata,
            rrf_score=rrf_scores[chunk_id],
            dense_rank=dense_ranks.get(chunk_id),
            bm25_rank=bm25_ranks.get(chunk_id),
            dense_distance=dense_distance_by_id.get(chunk_id),
            bm25_score=bm25_score_by_id.get(chunk_id),
        )

        sources.append(source)

        if source["source_type"] == "pdf":
            location = (
                f"Pages {source.get('page_start')}"
                f"-{source.get('page_end')}"
            )

        elif source["source_type"] == "youtube":
            location = (
                f"Vidéo {source.get('video_id')} "
                f"({source.get('start', 0):.1f}s"
                f"-{source.get('end', 0):.1f}s)"
            )

        else:
            location = "Localisation non renseignée"

        context_parts.append(
            f"""
SOURCE {rank}

Chunk : {chunk_id}
Type : {source['source_type']}
Document : {source['source']}
Section : {source['section']}
Localisation : {location}
Langue : {source['language']}

EXTRAIT :

{document}
"""
        )

    context = "\n".join(context_parts)

    # 5. Génération pédagogique Gemini

    prompt = f"""
Tu es un tuteur pédagogique spécialisé dans le Prompt Engineering.

QUESTION DE L'APPRENANT :

{question}

CONTEXTE DOCUMENTAIRE :

{context}

INSTRUCTIONS :

1. Réponds dans la même langue que la question.

2. Appuie tes explications sur les extraits fournis.

3. N'invente aucune information ni référence.

4. Si le contexte est insuffisant, indique-le clairement.

5. Explique les notions progressivement avec des exemples simples
   lorsque les sources le permettent.

6. Cite les sources utilisées avec leur identifiant de chunk.

7. Utilise exclusivement les informations issues des PDF.

8. Ne prétends pas qu'une source a été consultée si elle n'est pas
   présente dans le contexte.

FORMAT :

- Réponse directe.
- Explication pédagogique structurée.
- Exemple si pertinent.
- Références documentaires utilisées.
"""

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini n'a retourné aucun texte.")

    return {
        "answer": response.text,
        "sources": sources,
    }
