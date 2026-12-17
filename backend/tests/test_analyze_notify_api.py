import uuid

import chromadb

from app.api.jobs import get_notifier, get_parser_llm
from app.api.profile import get_store
from app.config import get_settings
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore

GOOD = """Need a FastAPI developer for an API
Fixed price: $1,500
Skills: FastAPI, PostgreSQL
Payment method verified
Proposals: Less than 5
"""


class FakeNotifier:
    def __init__(self):
        self.sent = []

    def send(self, text):
        self.sent.append(text)


def setup(client, monkeypatch, enabled=True):
    monkeypatch.setenv("TELEGRAM_ENABLED", "true" if enabled else "false")
    monkeypatch.setenv("NOTIFY_MIN_SCORE", "6")
    get_settings.cache_clear()
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    client.app.dependency_overrides[get_store] = lambda: store
    client.app.dependency_overrides[get_parser_llm] = lambda: None
    notifier = FakeNotifier()
    client.app.dependency_overrides[get_notifier] = lambda: notifier
    client.post(
        "/profile/notes",
        json={"title": "API work", "content": "Built FastAPI and PostgreSQL backends."},
    )
    return notifier


def test_strong_job_is_alerted_once(client, monkeypatch):
    notifier = setup(client, monkeypatch)
    job = client.post("/jobs", json={"raw_text": GOOD}).json()
    assert client.post(f"/jobs/{job['id']}/analyze").status_code == 200
    client.post(f"/jobs/{job['id']}/analyze")
    assert len(notifier.sent) == 1
    assert "Need a FastAPI developer" in notifier.sent[0]


def test_nothing_is_sent_when_disabled(client, monkeypatch):
    notifier = setup(client, monkeypatch, enabled=False)
    job = client.post("/jobs", json={"raw_text": GOOD}).json()
    client.post(f"/jobs/{job['id']}/analyze")
    assert notifier.sent == []


def test_scammy_job_is_not_alerted(client, monkeypatch):
    notifier = setup(client, monkeypatch)
    text = GOOD + "Contact me on Telegram and pay a registration fee."
    job = client.post("/jobs", json={"raw_text": text}).json()
    client.post(f"/jobs/{job['id']}/analyze")
    assert notifier.sent == []
