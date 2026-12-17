from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session

from app.api.jobs import NotifierDep
from app.config import get_settings
from app.db import get_session
from app.notifications.telegram import TelegramError
from app.services.app_settings import notifications_enabled, set_notifications_enabled

router = APIRouter(prefix="/settings", tags=["settings"])

SessionDep = Annotated[Session, Depends(get_session)]


class NotificationSettings(BaseModel):
    enabled: bool
    configured: bool
    min_score: float


class NotificationToggle(BaseModel):
    enabled: bool


def _read(session: Session, notifier: object | None) -> NotificationSettings:
    settings = get_settings()
    return NotificationSettings(
        enabled=notifications_enabled(session, settings),
        configured=notifier is not None,
        min_score=settings.notify_min_score,
    )


@router.get("/notifications", response_model=NotificationSettings)
def get_notification_settings(session: SessionDep, notifier: NotifierDep) -> NotificationSettings:
    """Whether Telegram alerts are on, and whether a bot token and chat id are set."""
    return _read(session, notifier)


@router.put("/notifications", response_model=NotificationSettings)
def put_notification_settings(
    data: NotificationToggle, session: SessionDep, notifier: NotifierDep
) -> NotificationSettings:
    """Turn Telegram alerts on or off without restarting."""
    set_notifications_enabled(session, data.enabled)
    return _read(session, notifier)


@router.post(
    "/notifications/test",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={409: {"description": "Telegram is not configured"}},
)
def send_test_notification(notifier: NotifierDep) -> None:
    """Send a test message so the bot token and chat id can be checked."""
    if notifier is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
    try:
        notifier.send("GigPilot test alert: Telegram is connected.")
    except TelegramError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(exc)) from exc
