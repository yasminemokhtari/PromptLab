import os
import re
from pathlib import Path
from threading import Lock

import chromadb
import torch
from dotenv import load_dotenv
from google import genai
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]
DB_DIR = PROJECT_DIR / "vector_db" / "pdf_only_prompt_engineering_e5_v1"

COLLECTION_NAME = "prompt_engineering_pdf_only_v1"
MODEL_NAME = "intfloat/multilingual-e5-base"
GEMINI_MODEL = "gemini-3.8-flash"
FALLBACK_GEMINI_MODEL = "gemini-3.5-flash-lite"

EXPECTED_COUNT = 72
DENSE_CANDIDATE_K = 15
BM25_CANDIDATE_K = 15
TOP_K = 5
RRF_K = 60

_resources = None
_initialization_lock = Lock()


# ============================================================
# TEXT PROCESSING
# ============================================================

def tokenize(text):
    """Tokenization compatible with English and French."""
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


def reciprocal_rank_fusion(dense_ids, bm25_ids):
    """Combine dense and BM25 rankings using RRF."""
    scores = {}
    dense_ranks = {}
    bm25_ranks = {}

    for rank, chunk_id in enumerate(dense_ids, start=1):
        scores[chunk_id] = (
            scores.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
        )
        dense_ranks[chunk_id] = rank

    for rank, chunk_id in enumerate(bm25_ids, start=1):
        scores[chunk_id] = (
            scores.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
        )
        bm25_ranks[chunk_id] = rank

    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    return ranked_ids, scores, dense_ranks, bm25_ranks


# ============================================================
# INITIALIZATION
# ============================================================

def initialize_rag():
    """Load ChromaDB, E5, BM25 and Gemini."""

    load_dotenv(PROJECT_DIR / ".env")

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Check the .env file in the project root."
        )

    if not DB_DIR.exists():
        raise FileNotFoundError(
            f"ChromaDB directory not found: {DB_DIR}"
        )

    print("Connecting to existing ChromaDB...")

    client = chromadb.PersistentClient(path=str(DB_DIR))

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    count = collection.count()

    if count != EXPECTED_COUNT:
        raise ValueError(
            f"{EXPECTED_COUNT} chunks expected, {count} found."
        )

    print("Loading documents for BM25...")

    corpus_data = collection.get(
        include=["documents", "metadatas"]
    )

    chunk_ids = corpus_data["ids"]
    documents = corpus_data["documents"]
    metadatas = corpus_data["metadatas"]

    if not documents or len(documents) != EXPECTED_COUNT:
        raise ValueError(
            "Could not load the 72 PDF documents from ChromaDB."
        )

    if len(chunk_ids) != len(set(chunk_ids)):
        raise ValueError("Duplicate chunk IDs detected.")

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

    device = (
        "mps"
        if torch.backends.mps.is_available()
        else "cpu"
    )

    print(f"Loading E5 model on {device}...")

    embedding_model = SentenceTransformer(
        MODEL_NAME,
        device=device
    )

    gemini_client = genai.Client(api_key=api_key)

    print(f"PromptLab RAG initialized: {count} chunks.")
    print(f"BM25 initialized on {len(tokenized_corpus)} documents.")
    print(f"E5 device: {device}")

    return {
        "collection": collection,
        "embedding_model": embedding_model,
        "gemini_client": gemini_client,
        "bm25": bm25,
        "chunk_ids": chunk_ids,
        "chunks_by_id": chunks_by_id,
    }


def get_resources():
    """Initialize the RAG only once, when first needed."""
    global _resources

    if _resources is None:
        with _initialization_lock:
            if _resources is None:
                _resources = initialize_rag()

    return _resources


# ============================================================
# SOURCE FORMATTING
# ============================================================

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
        "source": metadata.get("source", "Unknown source"),
        "section": metadata.get("section", "Section not specified"),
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

    return source


# ============================================================
# QUESTION ANSWERING
# ============================================================

def answer_question(question, resources=None, adaptive_context=None):
    question = question.strip()

    if not question:
        raise ValueError("The question cannot be empty.")

    if resources is None:
        resources = get_resources()

    embedding_model = resources["embedding_model"]
    collection = resources["collection"]
    gemini_client = resources["gemini_client"]
    bm25 = resources["bm25"]
    chunk_ids = resources["chunk_ids"]
    chunks_by_id = resources["chunks_by_id"]

    # 1. Dense semantic search with E5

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

    # 2. BM25 lexical search

    tokenized_question = tokenize(question)

    if not tokenized_question:
        raise ValueError(
            "The question contains no searchable terms."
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

    # 3. Reciprocal Rank Fusion

    ranked_ids, rrf_scores, dense_ranks, bm25_ranks = (
        reciprocal_rank_fusion(dense_ids, bm25_ids)
    )

    selected_ids = ranked_ids[:TOP_K]

    if not selected_ids:
        raise ValueError("No relevant document passages were found.")

    # 4. Prepare sources and context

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
        else:
            location = "Location not specified"

        context_parts.append(
            f"""
SOURCE {rank}
Chunk: {chunk_id}
Document: {source['source']}
Section: {source['section']}
Location: {location}
Language: {source['language']}

EXCERPT:
{document}
"""
        )

    context = "\n".join(context_parts)
    # Build a separate pedagogical context from the learner profile.
    adaptive_context_text = ""

    if adaptive_context:
        profile_lines = [
            "INDIVIDUAL LEARNING PROFILE:",
            f"Recorded answers: {adaptive_context['total_answers']}",
        ]

        total_answers = adaptive_context["total_answers"]
        correct_answers = adaptive_context["correct_answers"]

        if total_answers > 0:
            accuracy = 100 * correct_answers / total_answers
            profile_lines.append(
                f"Overall recorded accuracy: {accuracy:.1f}%"
            )
        else:
            profile_lines.append("No answers have been recorded yet.")

        skills = adaptive_context.get("skills", {})

        if skills:
            profile_lines.append("Skills with recorded observations:")
            for skill_id, data in skills.items():
                profile_lines.append(
                    f"- {skill_id}: estimated mastery "
                    f"{data['mastery']}%, "
                    f"{data['observations']} recorded answers"
                )
        else:
            profile_lines.append(
                "No skill has been assessed yet. "
                "Treat the learner's level as unknown."
            )

        recommendations = adaptive_context.get("recommendations", [])

        if recommendations:
            profile_lines.append("Current learning guidance:")
            for item in recommendations:
                profile_lines.append(
                    f"- {item['title']}: {item['action']}. "
                    f"{item['reason']}"
                )

        adaptive_context_text = "\n".join(profile_lines)


    # 5. Generate an educational answer with Gemini

    prompt = f"""
You are Nova, an educational tutor specialized in Prompt Engineering.

LEARNER QUESTION:
{question}

INDIVIDUAL ADAPTIVE CONTEXT:

{adaptive_context_text}

DOCUMENTARY CONTEXT:
{context}

INSTRUCTIONS:
1. Answer in the same language as the learner's question.
2. Base your explanations on the provided excerpts.
3. Do not invent information or references.
4. If the context is insufficient, clearly say so.
5. Explain concepts progressively with simple examples when supported.
6. Cite the chunk IDs of the sources you use.
7. Use exclusively the PDF excerpts for Prompt Engineering facts.
8. Use the individual adaptive context only to personalize the explanation, examples, level of detail, and learning guidance.
9. Never treat an unassessed skill as a weak skill.
10. Do not invent learner activity, mastery, or recommendations.
11. Do not claim to have consulted a source that is not in the context.

FORMAT:
- Direct answer.
- Structured educational explanation.
- Example when relevant.
- Documentary references used.
"""

    try:
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

    except Exception as exc:
        error_code = getattr(exc, "code", None)

        if error_code != 503 and "503" not in str(exc):
            raise

        print(
            f"Gemini primary model unavailable (503). "
            f"Trying fallback: {FALLBACK_GEMINI_MODEL}"
        )

        response = gemini_client.models.generate_content(
            model=FALLBACK_GEMINI_MODEL,
            contents=prompt
        )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return {
        "answer": response.text,
        "sources": sources,
    }


# ============================================================
# HEALTH / STATUS
# ============================================================

def get_rag_status():
    return {
        "status": "configured",
        "database_path": str(DB_DIR),
        "collection": COLLECTION_NAME,
        "expected_chunks": EXPECTED_COUNT,
        "model": MODEL_NAME,
        "gemini_model": GEMINI_MODEL,
    }
