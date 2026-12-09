import uuid

import chromadb
import pytest

from app.parsing.schema import ParsedJob
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore
from app.proposals.projects import build_query, pick_projects


@pytest.fixture
def store():
    s = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    s.add(1, "project", "Scraper", ["Built a playwright scraper with celery queues and proxies"])
    s.add(2, "project", "Shop API", ["FastAPI and PostgreSQL backend for an online shop"])
    s.add(3, "readme", "Chat app", ["React and websocket realtime chat front end"])
    s.add(4, "cv", "My CV", ["FastAPI PostgreSQL playwright react developer for five years"])
    return s


def test_build_query_uses_title_skills_and_text():
    q = build_query("API dev", ParsedJob(skills=["FastAPI", "Redis"]), "Need an API")
    assert "API dev" in q and "FastAPI Redis" in q and "Need an API" in q


def test_picks_most_relevant_first(store):
    picks = pick_projects(store, "FastAPI PostgreSQL backend")
    assert picks[0].title == "Shop API"


def test_one_entry_per_item_and_capped(store):
    picks = pick_projects(store, "FastAPI playwright react", limit=2)
    assert len(picks) == 2
    assert len({p.item_id for p in picks}) == 2


def test_cv_ranks_after_projects(store):
    picks = pick_projects(store, "FastAPI PostgreSQL playwright react developer", limit=4)
    kinds = [p.kind for p in picks]
    assert "cv" in kinds
    assert kinds[-1] == "cv"


def test_empty_store_returns_nothing():
    empty = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    assert pick_projects(empty, "anything") == []
