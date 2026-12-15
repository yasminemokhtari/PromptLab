import json
from pathlib import Path

import torch
import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parents[1]

CHUNKS_FILE = BASE_DIR / "data/prompt_engineering/processed/pdf_only_chunks_v1.jsonl"
DB_DIR = BASE_DIR / "vector_db/pdf_only_prompt_engineering_e5_v1"

MODEL_NAME = "intfloat/multilingual-e5-base"
COLLECTION_NAME = "prompt_engineering_pdf_only_v1"

EXPECTED_CHUNKS = 72
BATCH_SIZE = 8


def load_chunks():
    with CHUNKS_FILE.open(encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f if line.strip()]

    if len(chunks) != EXPECTED_CHUNKS:
        raise ValueError(f"72 chunks attendus, {len(chunks)} trouvés.")

    ids = [c["chunk_id"] for c in chunks]

    if len(ids) != len(set(ids)):
        raise ValueError("Identifiants dupliqués.")

    for c in chunks:
        if not c["text"].strip():
            raise ValueError(f"Texte vide : {c['chunk_id']}")
        if c["source_type"] != "pdf":
            raise ValueError(f"Source non PDF : {c['chunk_id']}")
        if c["language"] not in ("fr", "en"):
            raise ValueError(f"Langue invalide : {c['chunk_id']}")

    print("CORPUS CHARGÉ :", len(chunks), "chunks")
    return chunks


def prepare_metadata(chunk):
    return {
        "source": str(chunk["source"]),
        "source_type": "pdf",
        "language": str(chunk["language"]),
        "section": str(chunk.get("section") or ""),
        "subsection": str(chunk.get("subsection") or ""),
        "content_type": str(chunk["content_type"]),
        "learning_role": str(chunk["learning_role"]),
        "word_count": int(chunk["word_count"]),
        "location_unit": "page",
        "location_start": float(chunk["page_start"]),
        "location_end": float(chunk["page_end"]),
        "page_start": int(chunk["page_start"]),
        "page_end": int(chunk["page_end"]),
        "related_chunk_ids": json.dumps(
            chunk.get("related_chunk_ids", []),
            ensure_ascii=False
        ),
        "schema_version": "pdf_only_v1",
    }


def main():
    chunks = load_chunks()

    if DB_DIR.exists():
        raise FileExistsError(
            f"La base existe déjà : {DB_DIR}. "
            "Arrêt pour protéger les données."
        )

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print("PÉRIPHÉRIQUE :", device)
    print("CHARGEMENT DU MODÈLE :", MODEL_NAME)

    model = SentenceTransformer(
        MODEL_NAME,
        device=device,
        local_files_only=False
    )

    passages = ["passage: " + c["text"] for c in chunks]

    embeddings = model.encode(
        passages,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    if embeddings.shape != (EXPECTED_CHUNKS, 768):
        raise ValueError(f"Dimensions incorrectes : {embeddings.shape}")

    client = chromadb.PersistentClient(path=str(DB_DIR))

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    collection.add(
        ids=[c["chunk_id"] for c in chunks],
        embeddings=embeddings.tolist(),
        documents=[c["text"] for c in chunks],
        metadatas=[prepare_metadata(c) for c in chunks]
    )

    if collection.count() != EXPECTED_CHUNKS:
        raise RuntimeError("Vérification du nombre de chunks échouée.")

    print("\nINDEX PDF UNIQUEMENT : VALIDÉ")
    print("BASE :", DB_DIR)
    print("COLLECTION :", COLLECTION_NAME)
    print("CHUNKS INDEXÉS :", collection.count())


if __name__ == "__main__":
    main()
