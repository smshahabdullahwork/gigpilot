import pytest
from sqlmodel import Session, create_engine, select

from app.alerts.poll import poll_alerts
from app.alerts.schema import AlertEmail
from app.alerts.source import FakeAlertSource
from app.db import init_db
from app.models import Job

TEXT = """Build a FastAPI backend for a booking app
Fixed-price - $800 - need REST endpoints and tests.
View job
Scrape property sites into Google Sheets
Hourly - Expert - Playwright scraper with alerts.
View job
""".replace("`$", "$")


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    init_db(engine)
    with Session(engine) as s:
        yield s


def email(id_, text=TEXT):
    return AlertEmail(id=id_, sender="Upwork <a@upwork.com>", text=text)


def test_poll_stores_new_jobs(session):
    result = poll_alerts(session, FakeAlertSource([email("1")]))
    assert (result.emails, result.found, result.created, result.duplicates) == (1, 2, 2, 0)
    assert len(session.exec(select(Job)).all()) == 2


def test_second_poll_counts_duplicates(session):
    poll_alerts(session, FakeAlertSource([email("1")]))
    result = poll_alerts(session, FakeAlertSource([email("2")]))
    assert (result.created, result.duplicates) == (0, 2)
    jobs = session.exec(select(Job)).all()
    assert all(j.seen_count == 2 for j in jobs)


def test_non_job_emails_are_skipped(session):
    result = poll_alerts(session, FakeAlertSource([email("3", "Unsubscribe here")]))
    assert (result.emails, result.found, result.skipped_emails) == (1, 0, 1)
