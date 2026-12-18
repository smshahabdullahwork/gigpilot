import uuid

import chromadb
from fastapi.testclient import TestClient
from sqlmodel import Session, select

import app.api.profile as profile_api
import app.db as db_module
from app.main import create_app
from app.models import Job
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore
from app.seed import JOBS


def _wire(monkeypatch, engine):
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    monkeypatch.setattr(db_module, "get_engine", lambda: engine)
    monkeypatch.setattr(profile_api, "get_store", lambda: store)


def test_demo_mode_seeds_on_startup(engine, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("DB_AUTO_CREATE", "false")
    _wire(monkeypatch, engine)
    with TestClient(create_app()):
        pass
    with Session(engine) as session:
        assert len(session.exec(select(Job)).all()) == len(JOBS)


def test_normal_mode_does_not_seed(engine, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "false")
    monkeypatch.setenv("DB_AUTO_CREATE", "false")
    _wire(monkeypatch, engine)
    with TestClient(create_app()):
        pass
    with Session(engine) as session:
        assert session.exec(select(Job)).first() is None
