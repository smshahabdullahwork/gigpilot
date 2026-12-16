from datetime import timedelta

from sqlmodel import Session

from app.models import Job, Proposal
from app.models._base import utcnow


def _seed(engine) -> None:
    """A won Upwork backend job from last week and an old LinkedIn one still waiting."""
    now = utcnow()
    with Session(engine) as db:
        upwork = Job(raw_text="a", title="Django API", platform="upwork")
        linkedin = Job(raw_text="b", title="Flutter app", platform="linkedin")
        db.add_all([upwork, linkedin])
        db.commit()
        db.add(
            Proposal(
                job_id=upwork.id,
                body="b",
                status="hired",
                sent_at=now - timedelta(days=7),
                replied_at=now - timedelta(days=6),
                closed_at=now,
                connects_spent=10,
                earned_amount=100,
                earned_currency="USD",
            )
        )
        db.add(
            Proposal(job_id=linkedin.id, body="b", status="sent", sent_at=now - timedelta(days=60))
        )
        db.commit()


def test_empty_database_gives_an_empty_report(client):
    body = client.get("/analytics").json()
    assert body["outcomes"]["sent"] == 0 and body["outcomes"]["win_rate"] is None
    assert body["niches"] == [] and body["earnings"]["by_month"] == []


def test_report_covers_every_section(client, engine, monkeypatch):
    monkeypatch.setenv("PKR_RATES", '{"USD": 300}')
    monkeypatch.setenv("CONNECT_PRICE_USD", "0.2")
    from app.config import get_settings

    get_settings.cache_clear()
    _seed(engine)
    body = client.get("/analytics").json()
    assert (body["outcomes"]["sent"], body["outcomes"]["win_rate"]) == (2, 0.5)
    assert {n["niche"]: n["reply_rate"] for n in body["niches"]} == {"Backend": 1, "Mobile": 0}
    assert body["connects"]["cost_pkr"] == 600 and body["connects"]["roi"] == 49
    assert body["earnings"]["total_pkr"] == 30000


def test_filters_by_days_and_platform(client, engine):
    _seed(engine)
    recent = client.get("/analytics", params={"days": 30}).json()
    assert [n["niche"] for n in recent["niches"]] == ["Backend"]
    linkedin = client.get("/analytics", params={"platform": "linkedin"}).json()
    assert [n["niche"] for n in linkedin["niches"]] == ["Mobile"]


def test_bad_filters_are_422(client):
    assert client.get("/analytics", params={"days": 0}).status_code == 422
    assert client.get("/analytics", params={"platform": "myspace"}).status_code == 422


def test_full_flow_from_sent_to_earnings(client, engine):
    """Drive the real endpoints, so the report is tested against what they store."""
    with Session(engine) as db:
        job = Job(raw_text="a", title="Django API", parsed={"connects": 8})
        db.add(job)
        db.commit()
        db.add(Proposal(job_id=job.id, body="b"))
        db.commit()
    url = "/jobs/1/proposals/1"
    for status in ("approved", "sent", "replied", "hired"):
        assert client.post(f"{url}/status", json={"status": status}).status_code == 200
    assert client.put(f"{url}/outcome", json={"earned_amount": 10}).status_code == 200
    body = client.get("/analytics").json()
    assert body["outcomes"]["win_rate"] == 1
    assert body["connects"]["connects"] == 8
    assert body["earnings"]["total_pkr"] == 2800
