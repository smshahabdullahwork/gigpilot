from app.models import Job, Proposal
from app.proposals.status import ProposalStatus as S
from app.services.proposals import change_status


def _proposal(db, parsed, **fields) -> Proposal:
    job = Job(raw_text="Need a FastAPI backend", parsed=parsed)
    db.add(job)
    db.commit()
    proposal = Proposal(job_id=job.id, body="b", status="approved", **fields)
    db.add(proposal)
    db.commit()
    return proposal


def test_sending_copies_connects_from_the_posting(db):
    proposal = _proposal(db, {"connects": 12})
    assert change_status(db, proposal, S.SENT).connects_spent == 12


def test_connects_stay_unknown_when_the_posting_has_none(db):
    assert change_status(db, _proposal(db, {"connects": None}), S.SENT).connects_spent is None
    assert change_status(db, _proposal(db, None), S.SENT).connects_spent is None


def test_connects_entered_by_hand_are_kept(db):
    proposal = _proposal(db, {"connects": 12}, connects_spent=20)
    assert change_status(db, proposal, S.SENT).connects_spent == 20


def test_a_proposal_lost_before_sending_costs_nothing(db):
    assert change_status(db, _proposal(db, {"connects": 12}), S.LOST).connects_spent is None
