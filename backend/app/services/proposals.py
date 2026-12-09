from sqlmodel import Session, select

from app.llm import LLMClient
from app.models import Job, Proposal
from app.parsing.schema import ParsedJob
from app.profile.store import ProfileStore
from app.proposals.projects import build_query, pick_projects
from app.proposals.schema import ProposalOptions
from app.proposals.writer import write_proposal


def create_draft(
    session: Session,
    store: ProfileStore,
    job: Job,
    options: ProposalOptions,
    llm: LLMClient,
) -> Proposal:
    """Pick the best portfolio projects, write the proposal and save it as a draft."""
    parsed = ParsedJob.model_validate(job.parsed) if job.parsed else None
    projects = pick_projects(store, build_query(job.title, parsed, job.raw_text))
    draft = write_proposal(job.title, job.raw_text, projects, options, llm)
    proposal = Proposal(
        job_id=job.id,  # type: ignore[arg-type]
        body=draft.body,
        status="draft",
        parts=draft.model_dump(),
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
