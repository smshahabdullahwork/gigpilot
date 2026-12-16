from sqlmodel import Session, select

from app.llm import LLMClient
from app.models import Job, Proposal
from app.models._base import utcnow
from app.parsing.schema import ParsedJob
from app.profile.store import ProfileStore
from app.proposals.projects import build_query, pick_projects
from app.proposals.refine import MAX_LOOPS, PASS_SCORE, refine
from app.proposals.schema import ProposalOptions
from app.proposals.status import ProposalStatus, can_transition
from app.proposals.writer import write_proposal


def create_draft(
    session: Session,
    store: ProfileStore,
    job: Job,
    options: ProposalOptions,
    llm: LLMClient,
    *,
    refine_draft: bool = False,
    max_revisions: int = MAX_LOOPS,
    pass_score: float = PASS_SCORE,
) -> Proposal:
    """Pick the best portfolio projects, write the proposal and save it as a draft.

    With refine_draft the critic scores it and the reviser improves it (max 2 loops)."""
    parsed = ParsedJob.model_validate(job.parsed) if job.parsed else None
    projects = pick_projects(store, build_query(job.title, parsed, job.raw_text))
    draft = write_proposal(job.title, job.raw_text, projects, options, llm)
    critique = None
    first_score = None
    revisions = 0
    if refine_draft:
        result = refine(
            job.title,
            job.raw_text,
            draft,
            options,
            llm,
            max_loops=max_revisions,
            pass_score=pass_score,
        )
        draft, revisions = result.draft, result.revisions
        critique = result.critique.model_dump() | {"overall": result.critique.overall}
        first_score = result.first_critique.overall
    proposal = Proposal(
        job_id=job.id,  # type: ignore[arg-type]
        body=draft.body,
        status="draft",
        parts=draft.model_dump(),
        critique=critique,
        first_score=first_score,
        revisions=revisions,
        tone=options.tone.value,
        length=options.length.value,
        projects_used=[{"item_id": p.item_id, "title": p.title, "kind": p.kind} for p in projects],
    )
    session.add(proposal)
    session.commit()
    session.refresh(proposal)
    return proposal


def list_proposals(session: Session, job_id: int) -> list[Proposal]:
    stmt = select(Proposal).where(Proposal.job_id == job_id).order_by(Proposal.id.desc())  # type: ignore[attr-defined]
    return list(session.exec(stmt).all())


def get_proposal(session: Session, job_id: int, proposal_id: int) -> Proposal | None:
    proposal = session.get(Proposal, proposal_id)
    if proposal is None or proposal.job_id != job_id:
        return None
    return proposal


def update_body(session: Session, proposal: Proposal, body: str) -> Proposal:
    """Save a hand edit. The generated parts stay as written; only the final text changes."""
    proposal.body = body
    session.add(proposal)
    session.commit()
    session.refresh(proposal)
    return proposal


class OutcomeNotAllowed(ValueError):
    """The proposal is not far enough along to record this outcome."""


def record_outcome(
    session: Session,
    proposal: Proposal,
    *,
    connects_spent: int | None = None,
    earned_amount: float | None = None,
    earned_currency: str = "USD",
) -> Proposal:
    """Save what the bid cost and what it earned. Values left as None are not touched."""
    if connects_spent is not None:
        if proposal.sent_at is None:
            raise OutcomeNotAllowed("connects are only spent once a proposal is sent")
        proposal.connects_spent = connects_spent
    if earned_amount is not None:
        if proposal.status != ProposalStatus.HIRED:
            raise OutcomeNotAllowed("earnings can only be recorded on a hired proposal")
        proposal.earned_amount = earned_amount
        proposal.earned_currency = earned_currency
    session.add(proposal)
    session.commit()
    session.refresh(proposal)
    return proposal


class InvalidTransition(ValueError):
    """The requested status change is not allowed from the current status."""


# Which timestamp each status fills in.
_STATUS_TIMES = {
    ProposalStatus.SENT: "sent_at",
    ProposalStatus.REPLIED: "replied_at",
    ProposalStatus.HIRED: "closed_at",
    ProposalStatus.LOST: "closed_at",
}


def _listed_connects(session: Session, job_id: int) -> int | None:
    """Connects the posting asked for, when the parser found them."""
    job = session.get(Job, job_id)
    return job.parsed.get("connects") if job and job.parsed else None


def change_status(session: Session, proposal: Proposal, target: ProposalStatus) -> Proposal:
    if not can_transition(proposal.status, target):
        raise InvalidTransition(f"cannot move a {proposal.status} proposal to {target.value}")
    proposal.status = target.value
    if field := _STATUS_TIMES.get(target):
        setattr(proposal, field, utcnow())
    if target is ProposalStatus.SENT and proposal.connects_spent is None:
        proposal.connects_spent = _listed_connects(session, proposal.job_id)
    session.add(proposal)
    session.commit()
    session.refresh(proposal)
    return proposal


def list_by_status(
    session: Session, status: ProposalStatus | None = None, limit: int = 100
) -> list[Proposal]:
    """Proposals across all jobs, newest first, optionally only one status (the queue)."""
    stmt = select(Proposal).order_by(Proposal.id.desc()).limit(limit)  # type: ignore[attr-defined]
    if status is not None:
        stmt = stmt.where(Proposal.status == status.value)
    return list(session.exec(stmt).all())
