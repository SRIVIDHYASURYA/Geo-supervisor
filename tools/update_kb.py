"""Tool 2: update_kb() - Store tactical news in a knowledge base.

Tries to use ChromaDB for real semantic-search storage. If ChromaDB isn't
installed/available, falls back to a local JSON store in ./kb_store.json so
the pipeline still runs end-to-end.
"""

import json
import os
import uuid
from datetime import datetime, timezone

KB_JSON_FALLBACK_PATH = os.path.join(os.path.dirname(__file__), "..", "kb_store.json")
CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(__file__), "..", "chroma_db")
CHROMA_COLLECTION_NAME = "geo_supervisor_kb"

_chroma_collection = None
_chroma_checked = False


def _get_chroma_collection():
    """Lazily initialize a persistent ChromaDB collection. Returns None if unavailable."""
    global _chroma_collection, _chroma_checked
    if _chroma_checked:
        return _chroma_collection
    _chroma_checked = True
    try:
        import chromadb

        client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        _chroma_collection = client.get_or_create_collection(name=CHROMA_COLLECTION_NAME)
    except Exception:
        _chroma_collection = None
    return _chroma_collection


def _json_fallback_store(kb_id: str, headline: str, context: str, timestamp: str) -> None:
    data = []
    if os.path.exists(KB_JSON_FALLBACK_PATH):
        try:
            with open(KB_JSON_FALLBACK_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            data = []
    data.append(
        {
            "kb_id": kb_id,
            "headline": headline,
            "context": context,
            "timestamp": timestamp,
        }
    )
    with open(KB_JSON_FALLBACK_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def update_kb(headline: str, context: str = "") -> dict:
    """
    Store headline + context in a persistent, semantically queryable knowledge base.

    Args:
        headline: The news headline text.
        context: Optional strategic context.

    Returns:
        dict with action, headline, context, timestamp, and kb_id.
    """
    kb_id = f"kb_{uuid.uuid4().hex[:12]}"
    timestamp = datetime.now(timezone.utc).isoformat()
    document_text = f"{headline}\n{context}".strip()

    collection = _get_chroma_collection()
    if collection is not None:
        collection.add(
            documents=[document_text],
            metadatas=[{"headline": headline, "context": context, "timestamp": timestamp}],
            ids=[kb_id],
        )
    else:
        _json_fallback_store(kb_id, headline, context, timestamp)

    result = {
        "action": "update_kb",
        "headline": headline,
        "context": context,
        "kb_id": kb_id,
        "timestamp": timestamp,
    }
    return result


def query_kb(query_text: str, n_results: int = 5):
    """Helper: semantic query against the KB (ChromaDB) or naive substring search (fallback)."""
    collection = _get_chroma_collection()
    if collection is not None:
        return collection.query(query_texts=[query_text], n_results=n_results)

    if not os.path.exists(KB_JSON_FALLBACK_PATH):
        return []
    with open(KB_JSON_FALLBACK_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    query_lower = query_text.lower()
    matches = [d for d in data if query_lower in (d["headline"] + d["context"]).lower()]
    return matches[:n_results]
