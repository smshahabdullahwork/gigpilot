import logging

from sqlmodel import Session

from app.config import Settings
from app.models import Job
from app.models._base import utcnow
from app.notifications.message import format_job_alert
from app.notifications.rules import is_worth_alerting
from app.notifications.telegram import TelegramError, TelegramNotifier
from app.services.app_settings import notifications_enabled

log = logging.getLogger(__name__)


def notify_if_worthy(
    session: Session, job: Job, settings: Settings, notifier: TelegramNotifier | None
) -> bool:
    """Send one Telegram alert for a strong, clean job. Returns True when a message went out.

    Never raises: a Telegram outage must not break analysis. A failed send leaves
    `notified_at` empty so the next analysis can try again."""
    if notifier is None or job.notified_at is not None:
        return False
    if not notifications_enabled(session, settings):
        return False
    if not is_worth_alerting(job, settings.notify_min_score):
        return False
    try:
        notifier.send(format_job_alert(job))
    except TelegramError as exc:
        log.warning("telegram alert for job %s failed: %s", job.id, exc)
        return False
    job.notified_at = utcnow()
    session.add(job)
    session.commit()
    session.refresh(job)
    return True
