from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlmodel import Session

from app.config import get_settings
from app.db import get_session
from app.ingest.platforms import Platform
from app.language import detect_language
from app.language.explain import ExplainError, explain_job
from app.llm import LLMClient, LLMError, get_llm_client
from app.models import Job
from app.notifications.telegram import TelegramError, TelegramNotifier
from app.prep import InterviewPrep, PrepError, prepare_interview
from app.schemas.jobs import JobCreate, JobPage, JobRead
from app.schemas.language import JobExplanation
from app.services.analysis import analyze_and_store
from app.services.jobs import JobFilters, JobSort, ingest_job, list_jobs, parse_and_store
from app.services.notifications import notify_if_worthy

router = APIRouter(prefix="/jobs", tags=["jobs"])

SessionDep = Annotated[Session, Depends(get_session)]
MAX_PAGE = 100


def get_parser_llm() -> LLMClient | None:
    """LLM used for parsing, or None for regex-only. Overridden in tests."""
    return get_llm_client() if get_settings().parse_with_llm else None


ParserLLMDep = Annotated[LLMClient | None, Depends(get_parser_llm)]


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None or value.tzinfo is not None:
        return value
    return value.replace(tzinfo=UTC)


@router.get("", response_model=JobPage)
def get_jobs(
    session: SessionDep,
    platform: Platform | None = None,
    q: Annotated[str | None, Query(max_length=200, description="Words to match")] = None,
    since: Annotated[datetime | None, Query(description="Captured at or after")] = None,
    until: Annotated[datetime | None, Query(description="Captured before")] = None,
    sort: JobSort = JobSort.NEWEST,
    limit: Annotated[int, Query(ge=1, le=MAX_PAGE)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> JobPage:
    """List captured jobs, newest first."""
    since, until = _as_utc(since), _as_utc(until)
    if since and until and since >= until:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "since must be before until")
    filters = JobFilters(platform=platform, q=q, since=since, until=until)
    items, total = list_jobs(session, filters, limit=limit, offset=offset, sort=sort)
    return JobPage(
        items=[JobRead.model_validate(j) for j in items], total=total, limit=limit, offset=offset
    )


@router.get("/{job_id}", response_model=JobRead, responses={404: {"description": "No such job"}})
def get_job(job_id: int, session: SessionDep) -> JobRead:
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "job not found")
    return JobRead.model_validate(job)


@router.post(
    "",
    response_model=JobRead,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "Job was already captured; the existing record is returned"}},
)
def create_job(
    data: JobCreate, response: Response, session: SessionDep, llm: ParserLLMDep
) -> JobRead:
    """Capture a job from raw text and an optional link. Re-captures are deduped."""
    result = ingest_job(session, data)
    if not result.created:
        response.status_code = status.HTTP_200_OK
    else:
        mode = get_settings().parse_on_ingest
        if mode != "off":
            parse_and_store(session, result.job, llm if mode == "llm" else None)
    return JobRead.model_validate(result.job)


def get_notifier() -> TelegramNotifier | None:
    """Telegram sender, or None when no bot is configured. Overridden in tests."""
    try:
        return TelegramNotifier(get_settings())
    except TelegramError:
        return None


NotifierDep = Annotated[TelegramNotifier | None, Depends(get_notifier)]


@router.post(
    "/{job_id}/analyze", response_model=JobRead, responses={404: {"description": "No such job"}}
)
def analyze_job(
    job_id: int, session: SessionDep, llm: ParserLLMDep, notifier: NotifierDep
) -> JobRead:
    """Parse (if needed) and score a job on the rubric, with a reason for each score.

    Strong jobs with no high red flag also go out as a Telegram alert when that is on."""
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "job not found")
    analyze_and_store(session, job, llm)
    notify_if_worthy(session, job, get_settings(), notifier)
    return JobRead.model_validate(job)


def get_explain_llm() -> LLMClient:
    """LLM used for Urdu explanations. Overridden in tests."""
    return get_llm_client()


ExplainLLMDep = Annotated[LLMClient, Depends(get_explain_llm)]


@router.post(
    "/{job_id}/explain",
    response_model=JobExplanation,
    responses={404: {"description": "No such job"}, 502: {"description": "The LLM failed"}},
)
def explain_job_in_urdu(job_id: int, session: SessionDep, llm: ExplainLLMDep) -> JobExplanation:
    """Explain a job in simple Urdu (script and Roman Urdu) with key points."""
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "job not found")
    try:
        result = explain_job(job.title, job.raw_text, llm)
    except (LLMError, ExplainError) as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"could not explain job: {exc}") from exc
    return JobExplanation(
        job_id=job_id, posting_language=detect_language(job.raw_text), **result.model_dump()
    )


def get_prep_llm() -> LLMClient:
    """LLM used for interview prep. Overridden in tests."""
    return get_llm_client()


PrepLLMDep = Annotated[LLMClient, Depends(get_prep_llm)]


@router.post(
    "/{job_id}/prep",
    response_model=InterviewPrep,
    responses={404: {"description": "No such job"}, 502: {"description": "The LLM failed"}},
)
def prepare_for_client(job_id: int, session: SessionDep, llm: PrepLLMDep) -> InterviewPrep:
    """Likely client questions plus clarifying questions to ask before bidding."""
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "job not found")
    try:
        return prepare_interview(job.title, job.raw_text, llm)
    except (LLMError, PrepError) as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"could not prepare: {exc}") from exc


@router.post(
    "/{job_id}/parse", response_model=JobRead, responses={404: {"description": "No such job"}}
)
def parse_job_fields(job_id: int, session: SessionDep, llm: ParserLLMDep) -> JobRead:
    """Extract budget, skills, level, duration and client stats. Safe to call again."""
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "job not found")
    parse_and_store(session, job, llm)
    return JobRead.model_validate(job)
