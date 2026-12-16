from datetime import datetime

from sqlmodel import Session, select

from app.analytics.records import SentProposal, to_record
from app.ingest.platforms import Platform
from app.models import Job, Proposal


def load_sent(
    session: Session, *, since: datetime | None = None, platform: Platform | None = None
) -> list[SentProposal]:
    """Sent proposals with their job's niche, optionally only recent ones or one platform.

    The date check runs on the records because old rows fall back to their creation date."""
    query = select(Proposal, Job).join(Job, Proposal.job_id == Job.id)  # type: ignore[arg-type]
    if platform is not None:
        query = query.where(Job.platform == platform.value)
    records = [to_record(proposal, job) for proposal, job in session.exec(query).all()]
    return [r for r in records if r is not None and (since is None or r.sent_at >= since)]
