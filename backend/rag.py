"""Small retrieval step over the fraud-pattern notes in ./knowledge."""
from functools import lru_cache
from pathlib import Path

import chromadb

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"


@lru_cache(maxsize=1)
def _collection():
    # Chroma's default embedding model runs locally (downloaded on first use).
    col = chromadb.EphemeralClient().get_or_create_collection("fraud_patterns")
    files = sorted(KNOWLEDGE_DIR.glob("*.md"))
    if not files:
        raise RuntimeError("No .md files found in backend/knowledge")
    col.upsert(ids=[f.stem for f in files],
               documents=[f.read_text(encoding="utf-8") for f in files])
    return col


def search(query: str, k: int = 3) -> list[dict]:
    col = _collection()
    res = col.query(query_texts=[query], n_results=min(k, col.count()))
    return [{"id": i, "text": d} for i, d in zip(res["ids"][0], res["documents"][0])]
