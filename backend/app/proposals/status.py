from enum import StrEnum


class ProposalStatus(StrEnum):
    DRAFT = "draft"
    APPROVED = "approved"
    SENT = "sent"
    REPLIED = "replied"
    HIRED = "hired"
    LOST = "lost"


# A human approves before anything is sent, so `sent` is only reachable from `approved`.
TRANSITIONS: dict[ProposalStatus, frozenset[ProposalStatus]] = {
    ProposalStatus.DRAFT: frozenset({ProposalStatus.APPROVED, ProposalStatus.LOST}),
    ProposalStatus.APPROVED: frozenset(
        {ProposalStatus.DRAFT, ProposalStatus.SENT, ProposalStatus.LOST}
    ),
    ProposalStatus.SENT: frozenset({ProposalStatus.REPLIED, ProposalStatus.LOST}),
    ProposalStatus.REPLIED: frozenset({ProposalStatus.HIRED, ProposalStatus.LOST}),
    ProposalStatus.HIRED: frozenset(),
    ProposalStatus.LOST: frozenset(),
}


def can_transition(current: str, target: ProposalStatus) -> bool:
    try:
        return target in TRANSITIONS[ProposalStatus(current)]
    except ValueError:
        return False


def next_statuses(current: str) -> list[ProposalStatus]:
    try:
        allowed = TRANSITIONS[ProposalStatus(current)]
    except ValueError:
        return []
    return [s for s in ProposalStatus if s in allowed]
