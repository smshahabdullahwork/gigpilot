"""Fill an empty database with demo data through the same services the API uses."""

from sqlmodel import Session

from app.llm import LLMClient
from app.models import Job, Proposal
from app.profile.store import ProfileStore
from app.proposals.schema import ProposalOptions
from app.schemas.jobs import JobCreate
from app.seed.data import JOBS, NOTES
from app.services.analysis import analyze_and_store
from app.services.jobs import ingest_job
from app.services.profile import add_item
from app.services.proposals import create_draft


def seed_notes(session: Session, store: ProfileStore) -> int:
    """Add the sample portfolio notes. Safe to repeat: each note replaces itself."""
    for note in NOTES:
        add_item(
            session,
            store,
            kind="project",
            title=note.title,
            content=note.content,
            source=note.source,
        )
    return len(NOTES)


def seed_proposal(session: Session, store: ProfileStore, job: Job, llm: LLMClient) -> Proposal:
    """Draft one proposal for a job so the approval queue is not empty."""
    return create_draft(session, store, job, ProposalOptions(), llm, refine_draft=True)


def seed_jobs(session: Session, llm: LLMClient | None = None) -> list[Job]:
    """Capture and analyze the sample jobs. Safe to repeat: duplicates are deduped on ingest."""
    jobs = []
    for sample in JOBS:
        result = ingest_job(
            session, JobCreate(raw_text=sample.raw_text, url=sample.url, title=sample.title)
        )
        jobs.append(analyze_and_store(session, result.job, llm))
    return jobs
