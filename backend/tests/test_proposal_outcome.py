import pytest

from app.models import Job, Proposal
from app.models._base import utcnow
from app.services.proposals import OutcomeNotAllowed, record_outcome


def _proposal(db, status: str, sent: bool = True) -> Proposal:
    job = Job(raw_text="Need a FastAPI backend")
    db.add(job)
    db.commit()
    proposal = Proposal(job_id=job.id, body="b", status=status, sent_at=utcnow() if sent else None)
    db.add(proposal)
    db.commit()
    return proposal


def test_records_earnings_on_a_hired_proposal(db):
    p = record_outcome(db, _proposal(db, "hired"), earned_amount=500, earned_currency="GBP")
    assert (p.earned_amount, p.earned_currency) == (500, "GBP")


def test_updating_one_value_keeps_the_other(db):
    p = record_outcome(db, _proposal(db, "hired"), connects_spent=8, earned_amount=500)
    p = record_outcome(db, p, connects_spent=10)
    assert (p.connects_spent, p.earned_amount) == (10, 500)


def test_earnings_need_a_hire(db):
    with pytest.raises(OutcomeNotAllowed, match="hired"):
        record_outcome(db, _proposal(db, "replied"), earned_amount=500)


def test_connects_need_a_sent_proposal(db):
    with pytest.raises(OutcomeNotAllowed, match="sent"):
        record_outcome(db, _proposal(db, "approved", sent=False), connects_spent=5)
