from sqlmodel import Session, select

from app.analysis.graph import build_graph
from app.llm import LLMClient
from app.models import Job, ProfileItem
from app.models._base import utcnow
from app.parsing.schema import ParsedJob


def load_profile_text(session: Session) -> str:
    """Everything the user has uploaded, as one searchable blob."""
    return "\n".join(session.exec(select(ProfileItem.content)).all())


def analyze_and_store(session: Session, job: Job, llm: LLMClient | None = None) -> Job:
    """Run the ingest -> parse -> score graph for a job and save the result on it.

    Reuses the stored parse when there is one; otherwise parses and saves that too."""
    state: dict = {"raw_text": job.raw_text, "profile_text": load_profile_text(session)}
    if job.parsed is not None:
        state["parsed"] = ParsedJob.model_validate(job.parsed)
    out = build_graph(llm).invoke(state)

    if job.parsed is None:
        job.parsed = out["parsed"].model_dump(mode="json")
        job.parsed_at = utcnow()
        job.parsed_with_llm = out.get("used_llm", False)
    job.analysis = out["analysis"].model_dump(mode="json")
    job.red_flags = out["red_flags"].model_dump(mode="json")
    job.analyzed_at = utcnow()
    session.add(job)
    session.commit()
    session.refresh(job)
    return job
