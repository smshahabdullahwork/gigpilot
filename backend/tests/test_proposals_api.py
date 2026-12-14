import json
import uuid

import chromadb
import pytest

from app.api.jobs import get_parser_llm
from app.api.profile import get_store
from app.api.proposals import get_writer_llm
from app.config import get_settings
from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore

POSTING = "Need a FastAPI developer for a booking API\nFixed price: $1,500\nSkills: FastAPI"
REPLY = json.dumps({"hook": "H", "proof": "P", "plan": "L", "question": "Q?"})


@pytest.fixture
def pc(client):
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    client.app.dependency_overrides[get_store] = lambda: store
    client.app.dependency_overrides[get_parser_llm] = lambda: None
    fake = FakeProvider([REPLY])
    client.app.dependency_overrides[get_writer_llm] = lambda: LLMClient("fake", "m", fake=fake)
    client.fake = fake
    return client


def _job(c) -> int:
    return c.post("/jobs", json={"raw_text": POSTING}).json()["id"]


def test_draft_proposal_uses_portfolio_and_saves(pc):
    pc.post("/profile/notes", json={"title": "Booking", "content": "Built a FastAPI booking API."})
    job_id = _job(pc)
    resp = pc.post(f"/jobs/{job_id}/proposals", json={"tone": "friendly", "length": "short"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "draft"
    assert body["parts"]["hook"] == "H"
    assert body["tone"] == "friendly" and body["length"] == "short"
    assert [p["title"] for p in body["projects_used"]] == ["Booking"]
    assert "under 90 words" in pc.fake.calls[0][1]["content"]


def test_options_are_optional(pc):
    resp = pc.post(f"/jobs/{_job(pc)}/proposals")
    assert resp.status_code == 201
    assert resp.json()["tone"] == "professional"


def test_refine_false_skips_critic_and_reviser(pc):
    resp = pc.post(f"/jobs/{_job(pc)}/proposals?refine=false")
    assert resp.status_code == 201
    body = resp.json()
    assert body["critique"] is None and body["revisions"] == 0
    assert len(pc.fake.calls) == 1


def test_refine_default_returns_critique_scores(pc):
    body = pc.post(f"/jobs/{_job(pc)}/proposals").json()
    assert body["critique"]["overall"] <= 10
    assert set(body["critique"]) >= {"specificity", "relevance", "cliches", "length", "issues"}
    assert body["first_score"] is not None
    assert body["revisions"] <= 2


def test_refine_setting_turns_it_off(pc, monkeypatch):
    monkeypatch.setenv("REFINE_PROPOSALS", "false")
    get_settings.cache_clear()
    try:
        assert pc.post(f"/jobs/{_job(pc)}/proposals").json()["critique"] is None
        assert pc.post(f"/jobs/{_job(pc)}/proposals?refine=true").json()["critique"] is not None
    finally:
        get_settings.cache_clear()


def test_invalid_option_is_422(pc):
    assert pc.post(f"/jobs/{_job(pc)}/proposals", json={"tone": "rude"}).status_code == 422


def test_list_returns_saved_drafts(pc):
    job_id = _job(pc)
    pc.post(f"/jobs/{job_id}/proposals")
    pc.post(f"/jobs/{job_id}/proposals")
    drafts = pc.get(f"/jobs/{job_id}/proposals").json()
    assert len(drafts) == 2
    assert drafts[0]["id"] > drafts[1]["id"]


def test_unknown_job_is_404(pc):
    assert pc.post("/jobs/404/proposals").status_code == 404
    assert pc.get("/jobs/404/proposals").status_code == 404


def test_bad_llm_reply_is_502(pc):
    bad = FakeProvider(["no json here"])
    pc.app.dependency_overrides[get_writer_llm] = lambda: LLMClient("fake", "m", fake=bad)
    assert pc.post(f"/jobs/{_job(pc)}/proposals").status_code == 502


def test_edit_proposal_body(pc):
    job_id = _job(pc)
    pid = pc.post(f"/jobs/{job_id}/proposals").json()["id"]
    resp = pc.patch(f"/jobs/{job_id}/proposals/{pid}", json={"body": "Edited text"})
    assert resp.status_code == 200
    assert resp.json()["body"] == "Edited text"
    assert pc.get(f"/jobs/{job_id}/proposals").json()[0]["body"] == "Edited text"


def test_edit_proposal_errors(pc):
    job_id = _job(pc)
    pid = pc.post(f"/jobs/{job_id}/proposals").json()["id"]
    assert pc.patch(f"/jobs/{job_id}/proposals/999", json={"body": "x"}).status_code == 404
    assert pc.patch(f"/jobs/999/proposals/{pid}", json={"body": "x"}).status_code == 404
    assert pc.patch(f"/jobs/{job_id}/proposals/{pid}", json={"body": "  "}).status_code == 422


def _approved(pc) -> tuple[int, int]:
    job_id = _job(pc)
    pid = pc.post(f"/jobs/{job_id}/proposals").json()["id"]
    resp = pc.post(f"/jobs/{job_id}/proposals/{pid}/status", json={"status": "approved"})
    assert resp.status_code == 200
    return job_id, pid


def test_status_moves_forward_and_lists_next_options(pc):
    job_id, pid = _approved(pc)
    resp = pc.post(f"/jobs/{job_id}/proposals/{pid}/status", json={"status": "sent"})
    assert resp.json()["status"] == "sent"
    assert resp.json()["next_statuses"] == ["replied", "lost"]


def test_new_draft_offers_approve_or_lose(pc):
    job_id = _job(pc)
    body = pc.post(f"/jobs/{job_id}/proposals").json()
    assert body["next_statuses"] == ["approved", "lost"]


def test_skipping_approval_is_a_conflict(pc):
    job_id = _job(pc)
    pid = pc.post(f"/jobs/{job_id}/proposals").json()["id"]
    resp = pc.post(f"/jobs/{job_id}/proposals/{pid}/status", json={"status": "sent"})
    assert resp.status_code == 409
    assert pc.get(f"/jobs/{job_id}/proposals").json()[0]["status"] == "draft"


def test_status_errors(pc):
    job_id = _job(pc)
    pid = pc.post(f"/jobs/{job_id}/proposals").json()["id"]
    url = f"/jobs/{job_id}/proposals"
    assert pc.post(f"{url}/999/status", json={"status": "approved"}).status_code == 404
    assert pc.post("/jobs/999/proposals/1/status", json={"status": "approved"}).status_code == 404
    assert pc.post(f"{url}/{pid}/status", json={"status": "nope"}).status_code == 422


def test_queue_lists_by_status(pc):
    job_id, approved_id = _approved(pc)
    pc.post(f"/jobs/{job_id}/proposals")
    everything = pc.get("/proposals").json()
    assert len(everything) == 2
    queue = pc.get("/proposals", params={"status": "approved"}).json()
    assert [p["id"] for p in queue] == [approved_id]
    assert pc.get("/proposals", params={"status": "bogus"}).status_code == 422
    assert pc.get("/proposals", params={"limit": 0}).status_code == 422
