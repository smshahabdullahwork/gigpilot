from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, func, or_, select

from app.ingest.hashing import content_hash
from app.ingest.platforms import Platform, detect_platform
from app.ingest.urls import normalize_url
from app.llm import LLMClient
from app.models import Job
from app.models._base import utcnow
from app.parsing.parser import ParseOutcome, parse_job
from app.schemas.jobs import JobCreate

TITLE_MAX = 120


def derive_title(raw_text: str) -> str:
    """Use the first non-empty line as the title, trimmed on a word boundary."""
    first = next((line.strip() for line in raw_text.splitlines() if line.strip()), "")
    if len(first) <= TITLE_MAX:
        return first
    cut = first[:TITLE_MAX].rsplit(" ", 1)[0]
    return cut.rstrip(" ,.;:-") + "..."


@dataclass
class IngestResult:
    job: Job
    created: bool


def find_duplicate(session: Session, digest: str, canonical_url: str | None) -> Job | None:
    """Same text or the same canonical link means the same posting."""
    conditions = [Job.content_hash == digest]
    if canonical_url:
        conditions.append(Job.canonical_url == canonical_url)
    return session.exec(select(Job).where(or_(*conditions))).first()


class JobSort(StrEnum):
    NEWEST = "newest"
    LAST_SEEN = "last_seen"


@dataclass
class JobFilters:
    platform: Platform | None = None
    q: str | None = None
    since: datetime | None = None
    until: datetime | None = None


def list_jobs(
    session: Session,
    filters: JobFilters,
    limit: int = 20,
    offset: int = 0,
    sort: JobSort = JobSort.NEWEST,
) -> tuple[list[Job], int]:
    """Return one page of jobs plus the total that match."""
    query = select(Job)
    if filters.platform is not None:
        query = query.where(Job.platform == filters.platform.value)
    if filters.since is not None:
        query = query.where(Job.created_at >= filters.since)
    if filters.until is not None:
        query = query.where(Job.created_at < filters.until)
    for term in (filters.q or "").split():
        # Every word must appear somewhere; LIKE is case-insensitive for ASCII in SQLite.
        pattern = f"%{term}%"
        query = query.where(or_(col(Job.title).ilike(pattern), col(Job.raw_text).ilike(pattern)))
    total = session.exec(select(func.count()).select_from(query.subquery())).one()
    # Jobs that keep showing up in alerts are often still open, so they can float up.
    key = col(Job.last_seen_at if sort is JobSort.LAST_SEEN else Job.created_at)
    page = session.exec(
        query.order_by(key.desc(), col(Job.id).desc()).offset(offset).limit(limit)
    ).all()
    return list(page), total


def ingest_job(session: Session, data: JobCreate) -> IngestResult:
    """Store a captured job, or bump the existing record when it was seen before."""
    digest = content_hash(data.raw_text)
    canonical = normalize_url(data.url)

    existing = find_duplicate(session, digest, canonical)
    if existing is not None:
        return _mark_seen(session, existing, data, canonical)

    job = Job(
        raw_text=data.raw_text,
        title=data.title or derive_title(data.raw_text),
        url=data.url,
        canonical_url=canonical,
        platform=(data.platform or detect_platform(data.raw_text, data.url)).value,
        content_hash=digest,
    )
    session.add(job)
    try:
        session.commit()
    except IntegrityError:
        # Another request stored the same text between our lookup and insert.
        session.rollback()
        winner = find_duplicate(session, digest, canonical)
        if winner is None:
            raise
        return _mark_seen(session, winner, data, canonical)
    session.refresh(job)
    return IngestResult(job=job, created=True)


def _mark_seen(
    session: Session, existing: Job, data: JobCreate, canonical: str | None
) -> IngestResult:
    existing.seen_count += 1
    existing.last_seen_at = utcnow()
    if existing.url is None and data.url:
        existing.url = data.url
        existing.canonical_url = canonical
    session.add(existing)
    session.commit()
    session.refresh(existing)
    return IngestResult(job=existing, created=False)


def parse_and_store(session: Session, job: Job, client: LLMClient | None = None) -> ParseOutcome:
    """Run the parser on a stored job and save the structured fields on it."""
    outcome = parse_job(job.raw_text, client)
    job.parsed = outcome.parsed.model_dump(mode="json")
    job.parsed_at = utcnow()
    job.parsed_with_llm = outcome.used_llm
    if outcome.parsed.title and job.title == derive_title(job.raw_text):
        # The derived title is just the first line; a parsed title reads better.
        job.title = outcome.parsed.title
    session.add(job)
    session.commit()
    session.refresh(job)
    return outcome
