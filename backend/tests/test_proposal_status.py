import pytest

from app.proposals.status import ProposalStatus as S
from app.proposals.status import can_transition, next_statuses


def test_happy_path_is_allowed():
    path = ["draft", "approved", "sent", "replied", "hired"]
    for current, target in zip(path, path[1:], strict=False):
        assert can_transition(current, S(target))


def test_cannot_send_without_approval():
    assert not can_transition("draft", S.SENT)


def test_cannot_skip_ahead():
    assert not can_transition("sent", S.HIRED)
    assert not can_transition("approved", S.REPLIED)


def test_approval_can_be_withdrawn():
    assert can_transition("approved", S.DRAFT)


@pytest.mark.parametrize("final", ["hired", "lost"])
def test_final_states_are_final(final):
    assert next_statuses(final) == []
    assert not can_transition(final, S.DRAFT)


def test_anything_open_can_be_lost():
    for current in ["draft", "approved", "sent", "replied"]:
        assert can_transition(current, S.LOST)


def test_unknown_current_status_allows_nothing():
    assert not can_transition("weird", S.APPROVED)
    assert next_statuses("weird") == []


def test_next_statuses_keep_pipeline_order():
    assert next_statuses("approved") == [S.DRAFT, S.SENT, S.LOST]
