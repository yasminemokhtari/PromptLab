import json
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_PATH = BASE_DIR / "data/prompt_engineering/processed/pdf_chunks_clean_v4.jsonl"
OUTPUT_PATH = BASE_DIR / "data/prompt_engineering/processed/pdf_only_chunks_v1.jsonl"
AUDIT_PATH = BASE_DIR / "data/prompt_engineering/processed/pdf_only_chunks_v1_audit.json"

with INPUT_PATH.open(encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f if line.strip()]

if len(chunks) != 72:
    raise ValueError(f"72 chunks attendus, {len(chunks)} trouvés.")

for chunk in chunks:
    chunk_id = chunk["chunk_id"]

    if chunk_id.startswith("PROMPT_FR_"):
        chunk["language"] = "fr"
    elif chunk_id.startswith("PROMPT_EN_"):
        chunk["language"] = "en"
    else:
        raise ValueError(f"Identifiant inconnu : {chunk_id}")

    chunk["location_unit"] = "page"
    chunk["location_start"] = chunk["page_start"]
    chunk["location_end"] = chunk["page_end"]
    chunk["schema_version"] = "pdf_only_v1"

if len({c["chunk_id"] for c in chunks}) != 72:
    raise ValueError("Identifiants dupliqués.")

if any(not c["text"].strip() for c in chunks):
    raise ValueError("Texte vide détecté.")

if any(c["source_type"] != "pdf" for c in chunks):
    raise ValueError("Une source non PDF a été détectée.")

languages = Counter(c["language"] for c in chunks)

if languages != {"fr": 53, "en": 19}:
    raise ValueError(f"Répartition linguistique inattendue : {languages}")

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT_PATH.open("w", encoding="utf-8") as f:
    for chunk in chunks:
        f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

audit = {
    "schema_version": "pdf_only_v1",
    "total_chunks": len(chunks),
    "languages": dict(languages),
    "sources": dict(Counter(c["source"] for c in chunks)),
    "source_types": dict(Counter(c["source_type"] for c in chunks)),
    "validation": "PASSED",
}

with AUDIT_PATH.open("w", encoding="utf-8") as f:
    json.dump(audit, f, ensure_ascii=False, indent=2)

print("CORPUS PDF UNIQUEMENT : VALIDÉ")
print("Chunks :", len(chunks))
print("Langues :", dict(languages))
print("Sources :", audit["sources"])
print("Fichier :", OUTPUT_PATH)
print("Audit :", AUDIT_PATH)
