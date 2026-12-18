import uuid

import chromadb

from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore


def _store() -> ProfileStore:
    return ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)


def test_adding_no_chunks_stores_nothing():
    store = _store()
    store.add(1, "project", "Empty", [])
    assert store.search("anything") == []


def test_search_ranks_the_matching_chunk_first():
    store = _store()
    store.add(1, "project", "API", ["FastAPI service with PostgreSQL and pytest"])
    store.add(2, "project", "Art", ["Watercolor painting of mountains and lakes"])
    hits = store.search("FastAPI PostgreSQL", limit=2)
    assert hits[0].item_id == 1
    assert hits[0].title == "API" and hits[0].kind == "project"
