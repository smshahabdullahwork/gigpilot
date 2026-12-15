from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.alerts.gmail import GmailError, GmailSource
from app.alerts.poll import PollResult, poll_alerts
from app.alerts.schema import AlertEmail
from app.alerts.source import AlertSource, FakeAlertSource
from app.config import get_settings
from app.db import get_session

router = APIRouter(prefix="/alerts", tags=["alerts"])

SessionDep = Annotated[Session, Depends(get_session)]


class PollOut(BaseModel):
    emails: int
    found: int
    created: int
    duplicates: int
    skipped_emails: int


class EmailIn(BaseModel):
    """An alert email pasted or forwarded by hand."""

    sender: str = Field(default="", max_length=300)
    subject: str = Field(default="", max_length=500)
    text: str = Field(min_length=1, max_length=200_000)
    links: list[str] = Field(default_factory=list, max_length=200)


def get_alert_source() -> AlertSource:
    """The Gmail source when enabled. Overridden in tests."""
    settings = get_settings()
    if not settings.gmail_enabled:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Gmail polling is disabled")
    try:
        return GmailSource(settings)
    except GmailError as exc:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc)) from exc


def _out(result: PollResult) -> PollOut:
    return PollOut(**asdict(result))


@router.post("/poll", response_model=PollOut)
def poll(session: SessionDep, source: Annotated[AlertSource, Depends(get_alert_source)]) -> PollOut:
    """Fetch recent job-alert emails from Gmail and ingest the jobs in them."""
    try:
        return _out(poll_alerts(session, source))
    except GmailError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(exc)) from exc


@router.post("/email", response_model=PollOut)
def ingest_email(body: EmailIn, session: SessionDep) -> PollOut:
    """Parse one alert email you already have and ingest its jobs (no Gmail needed)."""
    email = AlertEmail(
        id="manual", sender=body.sender, subject=body.subject, text=body.text, links=body.links
    )
    return _out(poll_alerts(session, FakeAlertSource([email])))
