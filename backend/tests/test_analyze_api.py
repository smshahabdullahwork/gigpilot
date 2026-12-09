import uuid

import chromadb

from app.api.jobs import get_parser_llm
from app.api.profile import get_store
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore

POSTING = """Need a FastAPI developer for an API
Fixed price: $1,500
Skills: FastAPI, PostgreSQL
Payment method verified
Proposals: Less than 5
"""


def _no_llm(client):
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    client.app.dependency_overrides[get_store] = lambda: store
    client.app.dependency_overrides[get_parser_llm] = lambda: None


def test_analyze_returns_scores_with_reasons(client):
    _no_llm(client)
    client.post(
        "/profile/notes",
        json={"title": "API work", "content": "Built FastAPI and PostgreSQL backends."},
    )
    job = client.post("/jobs", json={"raw_text": POSTING}).json()
    resp = client.post(f"/jobs/{job['id']}/analyze")
    assert resp.status_code == 200
    analysis = resp.json()["analysis"]
    assert analysis["skill_fit"]["score"] == 10
    assert analysis["competition"]["score"] == 10
    for key in ("skill_fit", "budget", "client_quality", "competition"):
        assert analysis[key]["reason"]
    assert 0 <= analysis["overall"] <= 10
    assert resp.json()["analyzed_at"]


def test_analyze_returns_red_flags(client):
    _no_llm(client)
    text = POSTING + "Please contact me on Telegram and pay a registration fee."
    job = client.post("/jobs", json={"raw_text": text}).json()
    flags = client.post(f"/jobs/{job['id']}/analyze").json()["red_flags"]
    assert flags["max_severity"] == "high"
    assert {f["code"] for f in flags["flags"]} == {"messaging_app_contact", "upfront_payment"}
    assert client.get(f"/jobs/{job['id']}").json()["red_flags"] == flags


def test_clean_job_has_empty_red_flags(client):
    _no_llm(client)
    job = client.post("/jobs", json={"raw_text": POSTING}).json()
    flags = client.post(f"/jobs/{job['id']}/analyze").json()["red_flags"]
    assert flags == {"flags": [], "max_severity": None}


def test_analysis_persists_and_can_be_rerun(client):
    _no_llm(client)
    job = client.post("/jobs", json={"raw_text": POSTING}).json()
    assert client.get(f"/jobs/{job['id']}").json()["analysis"] is None
    first = client.post(f"/jobs/{job['id']}/analyze").json()
    assert client.get(f"/jobs/{job['id']}").json()["analysis"] == first["analysis"]
    assert client.post(f"/jobs/{job['id']}/analyze").status_code == 200


def test_analyze_unknown_job_is_404(client):
    _no_llm(client)
    assert client.post("/jobs/404/analyze").status_code == 404
