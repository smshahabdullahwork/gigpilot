from dataclasses import dataclass
from datetime import UTC, datetime

from app.analytics.niches import niche_for_job
from app.models import Job, Proposal
from app.proposals.status import ProposalStatus

_SENT = {ProposalStatus.SENT, ProposalStatus.REPLIED, ProposalStatus.HIRED}
_REPLIED = {ProposalStatus.REPLIED, ProposalStatus.HIRED}


def as_utc(value: datetime | None) -> datetime | None:
    """SQLite hands back naive datetimes; they are stored in UTC."""
    return value.replace(tzinfo=UTC) if value and value.tzinfo is None else value


@dataclass(frozen=True)
class SentProposal:
    """One proposal that reached a client, reduced to what the metrics need."""

    niche: str
    sent_at: datetime
    replied: bool
    hired: bool
    lost: bool
    closed_at: datetime | None = None
    connects: int | None = None
    earned: float | None = None
    currency: str | None = None


def to_record(proposal: Proposal, job: Job) -> SentProposal | None:
    """None when the proposal was never sent, as far as we know.

    Proposals from before status times were stored fall back to their status and creation
    date. An old lost one is skipped: nothing says whether it went out."""
    if proposal.sent_at is None and proposal.status not in _SENT:
        return None
    return SentProposal(
        niche=niche_for_job(job.title, (job.parsed or {}).get("skills") or []),
        sent_at=as_utc(proposal.sent_at or proposal.created_at),  # type: ignore[arg-type]
        replied=proposal.replied_at is not None or proposal.status in _REPLIED,
        hired=proposal.status == ProposalStatus.HIRED,
        lost=proposal.status == ProposalStatus.LOST,
        closed_at=as_utc(proposal.closed_at),
        connects=proposal.connects_spent,
        earned=proposal.earned_amount,
        currency=proposal.earned_currency,
    )
