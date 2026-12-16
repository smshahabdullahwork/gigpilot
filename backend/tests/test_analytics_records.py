from datetime import UTC, datetime

from app.analytics.records import to_record
from app.models import Job, Proposal

SENT = datetime(2026, 12, 1, 9, tzinfo=UTC)
JOB = Job(raw_text="x", title="Django API", parsed={"skills": ["Django"]})


def _record(**fields):
    return to_record(Proposal(job_id=1, body="b", **fields), JOB)


def test_unsent_proposals_are_left_out():
    assert _record(status="draft") is None
    assert _record(status="approved") is None
    assert _record(status="lost") is None


def test_lost_after_a_reply_counts_as_replied():
    record = _record(status="lost", sent_at=SENT, replied_at=SENT)
    assert record.replied and record.lost and not record.hired


def test_lost_without_a_reply_does_not():
    assert not _record(status="lost", sent_at=SENT).replied


def test_rows_without_times_fall_back_to_status():
    record = _record(status="hired", created_at=SENT)
    assert record.replied and record.hired
    assert record.sent_at == SENT


def test_naive_database_times_become_utc():
    assert _record(status="sent", sent_at=SENT.replace(tzinfo=None)).sent_at == SENT


def test_niche_comes_from_the_job():
    assert _record(status="sent", sent_at=SENT).niche == "Backend"
    bare = to_record(Proposal(job_id=1, body="b", status="sent"), Job(raw_text="x"))
    assert bare.niche == "Other"
