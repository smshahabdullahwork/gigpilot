import json
import uuid

import chromadb

from app.api.jobs import get_parser_llm, get_prep_llm
from app.api.profile import get_store
from app.api.proposals import get_writer_llm
from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore

POSTING = """Need a FastAPI developer for a booking API
Fixed price: $1,500
Skills: FastAPI, PostgreSQL
Payment method verified
Proposals: Less than 5
"""
DRAFT = {
    "hook": "Your booking API needs clean FastAPI endpoints and a solid PostgreSQL schema.",
    "proof": "I built a FastAPI booking backend with PostgreSQL for a salon chain.",
    "plan": "Week one: schema and auth. Week two: booking endpoints and tests.",
    "question": "Which calendar system do you need to sync with?",
}
PREP = {"likely_questions": ["Have you built booking systems?"], "clarifying_questions": ["Sync?"]}


def _llm(messages: list[dict]) -> str:
    system = messages[0]["content"]
    if "interview" in system or "client chat" in system:
        return json.dumps(PREP)
    if "critic" in system.lower() or "score" in system.lower():
        return json.dumps(
            {"specificity": 9, "relevance": 9, "cliches": 9, "length": 9, "issues": []}
        )
    return json.dumps(DRAFT)


def test_raw_text_to_analysis_to_proposal_and_prep(client):
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    llm = LLMClient("fake", "m", fake=FakeProvider(_llm))
    client.app.dependency_overrides[get_store] = lambda: store
    client.app.dependency_overrides[get_parser_llm] = lambda: None
    client.app.dependency_overrides[get_writer_llm] = lambda: llm
    client.app.dependency_overrides[get_prep_llm] = lambda: llm

    client.post(
        "/profile/notes",
        json={"title": "Booking API", "content": "Built a FastAPI and PostgreSQL booking API."},
    )
    job = client.post("/jobs", json={"raw_text": POSTING}).json()

    analyzed = client.post(f"/jobs/{job['id']}/analyze").json()
    assert analyzed["analysis"]["skill_fit"]["score"] == 10
    assert analyzed["red_flags"]["flags"] == []

    resp = client.post(f"/jobs/{job['id']}/proposals", json={"tone": "friendly"})
    assert resp.status_code == 201
    proposal = resp.json()
    assert proposal["status"] == "draft"
    assert proposal["parts"]["hook"] == DRAFT["hook"]
    assert [p["title"] for p in proposal["projects_used"]] == ["Booking API"]
    assert proposal["critique"]["overall"] >= 8

    saved = client.get(f"/jobs/{job['id']}/proposals").json()
    assert [p["id"] for p in saved] == [proposal["id"]]

    prep = client.post(f"/jobs/{job['id']}/prep").json()
    assert prep["clarifying_questions"] == ["Sync?"]
