import pytest

from app.alerts.parser import parse_alert, platform_from_sender
from app.alerts.schema import AlertEmail
from app.ingest.platforms import Platform

UPWORK_DIGEST = """New jobs matching your saved search

Build a FastAPI backend for a booking app
Fixed-price - Intermediate - Est. budget: $800
We need REST endpoints, auth and tests for a small booking product.

View job

Scrape 5 property sites into Google Sheets
Hourly: $20-$35 - Expert
Playwright scraper with daily schedule and alerts.

View job

You're receiving this because of your saved search. Unsubscribe
"""


def digest(links=None):
    return AlertEmail(
        id="1",
        sender="Upwork <donotreply@upwork.com>",
        subject="New jobs",
        text=UPWORK_DIGEST,
        links=links
        if links is not None
        else [
            "https://www.upwork.com/jobs/~01aaa",
            "https://www.upwork.com/jobs/~02bbb",
            "https://www.upwork.com/nx/unsubscribe",
        ],
    )


def test_splits_digest_into_jobs_with_links():
    jobs = parse_alert(digest())
    assert [j.title for j in jobs] == [
        "Build a FastAPI backend for a booking app",
        "Scrape 5 property sites into Google Sheets",
    ]
    assert [j.url for j in jobs] == [
        "https://www.upwork.com/jobs/~01aaa",
        "https://www.upwork.com/jobs/~02bbb",
    ]
    assert all(j.platform is Platform.UPWORK for j in jobs)


def test_drops_boilerplate_lines():
    for job in parse_alert(digest()):
        assert "Unsubscribe" not in job.raw_text
        assert "saved search" not in job.raw_text


def test_links_are_skipped_when_they_do_not_line_up():
    jobs = parse_alert(digest(links=["https://www.upwork.com/jobs/~01aaa"]))
    assert len(jobs) == 2
    assert all(j.url is None for j in jobs)


def test_non_job_email_gives_nothing():
    email = AlertEmail(id="2", sender="news@upwork.com", text="Unsubscribe\nPrivacy policy")
    assert parse_alert(email) == []


@pytest.mark.parametrize(
    ("sender", "expected"),
    [
        ("LinkedIn Job Alerts <jobalerts-noreply@linkedin.com>", Platform.LINKEDIN),
        ("Fiverr <no-reply@fiverr.com>", Platform.FIVERR),
        ("someone@example.com", None),
    ],
)
def test_platform_from_sender(sender, expected):
    assert platform_from_sender(sender) is expected
