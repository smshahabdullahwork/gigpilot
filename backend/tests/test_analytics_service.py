from datetime import UTC, datetime

import pytest

from app.ingest.platforms import Platform
from app.models import Job, Proposal
from app.services.analytics import load_sent

NOV = datetime(2026, 11, 1, tzinfo=UTC)
DEC = datetime(2026, 12, 1, tzinfo=UTC)


@pytest.fixture
def sent(db):
    for platform, title, sent_at in [
        ("upwork", "Django API", NOV),
        ("linkedin", "Flutter app", DEC),
    ]:
        job = Job(raw_text="x", title=title, platform=platform)
        db.add(job)
        db.commit()
        db.add(Proposal(job_id=job.id, body="b", status="sent", sent_at=sent_at))
        db.add(Proposal(job_id=job.id, body="b", status="draft"))
    db.commit()
    return db


def test_loads_only_sent_proposals(sent):
    assert sorted(r.niche for r in load_sent(sent)) == ["Backend", "Mobile"]


def test_filters_by_sent_date_inclusive(sent):
    assert [r.sent_at for r in load_sent(sent, since=DEC)] == [DEC]


def test_filters_by_platform(sent):
    assert [r.niche for r in load_sent(sent, platform=Platform.UPWORK)] == ["Backend"]
