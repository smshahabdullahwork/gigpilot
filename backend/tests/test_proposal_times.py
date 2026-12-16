import pytest

from app.models import Job, Proposal
from app.proposals.status import ProposalStatus as S
from app.services.proposals import change_status


@pytest.fixture
def proposal(db):
    job = Job(raw_text="Need a FastAPI backend")
    db.add(job)
    db.commit()
    p = Proposal(job_id=job.id, body="b")
    db.add(p)
    db.commit()
    return p


def _move(db, proposal, *targets):
    for target in targets:
        change_status(db, proposal, target)


def test_approving_sets_no_times(db, proposal):
    _move(db, proposal, S.APPROVED)
    assert (proposal.sent_at, proposal.replied_at, proposal.closed_at) == (None, None, None)


def test_won_proposal_has_every_time_in_order(db, proposal):
    _move(db, proposal, S.APPROVED, S.SENT, S.REPLIED, S.HIRED)
    assert proposal.sent_at <= proposal.replied_at <= proposal.closed_at


def test_lost_after_reply_still_remembers_the_reply(db, proposal):
    _move(db, proposal, S.APPROVED, S.SENT, S.REPLIED, S.LOST)
    assert proposal.status == "lost"
    assert proposal.replied_at is not None and proposal.closed_at is not None


def test_lost_before_sending_was_never_sent(db, proposal):
    _move(db, proposal, S.LOST)
    assert proposal.sent_at is None and proposal.closed_at is not None
