from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlmodel import Session

from app.db import get_session
from app.schemas.jobs import JobCreate, JobRead
from app.services.jobs import ingest_job

router = APIRouter(prefix="/jobs", tags=["jobs"])

SessionDep = Annotated[Session, Depends(get_session)]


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
