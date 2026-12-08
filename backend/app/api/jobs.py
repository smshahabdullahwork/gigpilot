from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlmodel import Session

from app.db import get_session
from app.ingest.platforms import Platform
from app.schemas.jobs import JobCreate, JobPage, JobRead
from app.services.jobs import JobFilters, ingest_job, list_jobs

router = APIRouter(prefix="/jobs", tags=["jobs"])

SessionDep = Annotated[Session, Depends(get_session)]
MAX_PAGE = 100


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
    limit: Annotated[int, Query(ge=1, le=MAX_PAGE)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> JobPage:
    """List captured jobs, newest first."""
    since, until = _as_utc(since), _as_utc(until)
    if since and until and since >= until:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "since must be before until")
    filters = JobFilters(platform=platform, q=q, since=since, until=until)
    items, total = list_jobs(session, filters, limit=limit, offset=offset)
    return JobPage(
        items=[JobRead.model_validate(j) for j in items], total=total, limit=limit, offset=offset
    )


@router.post(
    "",
    response_model=JobRead,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "Job was already captured; the existing record is returned"}},
)
def create_job(data: JobCreate, response: Response, session: SessionDep) -> JobRead:
    """Capture a job from raw text and an optional link. Re-captures are deduped."""
    result = ingest_job(session, data)
    if not result.created:
        response.status_code = status.HTTP_200_OK
    return JobRead.model_validate(result.job)
