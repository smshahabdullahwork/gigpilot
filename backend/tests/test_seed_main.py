import uuid

import chromadb
from sqlmodel import Session, select

import app.seed.__main__ as seed_main
from app.models import Job, Proposal
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore
from app.seed import JOBS


def test_main_seeds_everything_once(engine, monkeypatch):
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setattr(seed_main, "get_engine", lambda: engine)
    monkeypatch.setattr(seed_main, "get_store", lambda: store)
    monkeypatch.setattr(seed_main, "init_db", lambda: None)
    seed_main.main()
    seed_main.main()
    with Session(engine) as session:
        assert len(session.exec(select(Job)).all()) == len(JOBS)
        assert len(session.exec(select(Proposal)).all()) == 1
