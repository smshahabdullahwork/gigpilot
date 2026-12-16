import pytest
from sqlmodel import Session

from app.models import Job, Proposal
from app.models._base import utcnow


@pytest.fixture
def hired_url(client, engine) -> str:
    with Session(engine) as db:
        job = Job(raw_text="Need a FastAPI backend")
        db.add(job)
        db.commit()
        proposal = Proposal(job_id=job.id, body="b", status="hired", sent_at=utcnow())
        db.add(proposal)
        db.commit()
        return f"/jobs/{job.id}/proposals/{proposal.id}"


def test_saves_and_returns_the_outcome(client, hired_url):
    body = {"connects_spent": 16, "earned_amount": 750, "earned_currency": "gbp"}
    resp = client.put(f"{hired_url}/outcome", json=body)
    assert resp.status_code == 200
    saved = client.get("/proposals").json()[0]
    assert (saved["connects_spent"], saved["earned_amount"]) == (16, 750)
    assert saved["earned_currency"] == "GBP"


def test_unsupported_currency_is_rejected_with_the_setting_name(client, hired_url):
    resp = client.put(f"{hired_url}/outcome", json={"earned_amount": 10, "earned_currency": "XYZ"})
    assert resp.status_code == 422
    assert "PKR_RATES" in resp.json()["detail"]
    assert client.get("/proposals").json()[0]["earned_amount"] is None


def test_negative_values_are_rejected(client, hired_url):
    assert client.put(f"{hired_url}/outcome", json={"connects_spent": -1}).status_code == 422
    assert client.put(f"{hired_url}/outcome", json={"earned_amount": -1}).status_code == 422


def test_unsent_proposal_is_a_conflict(client, engine):
    with Session(engine) as db:
        job = Job(raw_text="Need a FastAPI backend")
        db.add(job)
        db.commit()
        db.add(Proposal(job_id=job.id, body="b"))
        db.commit()
    resp = client.put("/jobs/1/proposals/1/outcome", json={"connects_spent": 4})
    assert resp.status_code == 409


def test_unknown_proposal_is_404(client, hired_url):
    assert client.put("/jobs/1/proposals/99/outcome", json={}).status_code == 404
    assert client.put("/jobs/99/proposals/1/outcome", json={}).status_code == 404
