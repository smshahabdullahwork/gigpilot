import logging
from dataclasses import dataclass

from sqlmodel import Session

from app.alerts.parser import parse_alert
from app.alerts.source import AlertSource
from app.services.jobs import ingest_job

log = logging.getLogger(__name__)


@dataclass
class PollResult:
    emails: int = 0
    found: int = 0
    created: int = 0
    duplicates: int = 0
    skipped_emails: int = 0


def poll_alerts(session: Session, source: AlertSource) -> PollResult:
    """Fetch alert emails, parse the jobs inside and store the new ones."""
    result = PollResult()
    for email in source.fetch():
        result.emails += 1
        try:
            jobs = parse_alert(email)
        except ValueError:
            log.warning("could not parse alert email %s", email.id)
            result.skipped_emails += 1
            continue
        if not jobs:
            result.skipped_emails += 1
            continue
        for data in jobs:
            result.found += 1
            if ingest_job(session, data).created:
                result.created += 1
            else:
                result.duplicates += 1
    return result
