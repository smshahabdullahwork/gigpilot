import pytest

from app.alerts.schema import AlertEmail
from app.alerts.source import FakeAlertSource
from app.api.alerts import get_alert_source
from app.config import get_settings

DIGEST = """Build a FastAPI backend for a booking app
Fixed-price - $800 - REST endpoints and tests.
View job
""".replace("`$", "$")


@pytest.fixture
def fake_source(client):
    source = FakeAlertSource([AlertEmail(id="1", sender="a@upwork.com", text=DIGEST)])
    client.app.dependency_overrides[get_alert_source] = lambda: source
    return source


def test_poll_ingests_jobs(client, fake_source):
    res = client.post("/alerts/poll")
    assert res.status_code == 200
    assert res.json() == {
        "emails": 1,
        "found": 1,
        "created": 1,
        "duplicates": 0,
        "skipped_emails": 0,
    }
    assert client.get("/jobs").json()["total"] == 1


def test_poll_is_503_when_disabled(client):
    res = client.post("/alerts/poll")
    assert res.status_code == 503
    assert "disabled" in res.json()["detail"]


def test_poll_is_503_when_credentials_missing(client, monkeypatch):
    monkeypatch.setenv("GMAIL_ENABLED", "true")
    get_settings.cache_clear()
    res = client.post("/alerts/poll")
    assert res.status_code == 503
    assert "GMAIL_CLIENT_ID" in res.json()["detail"]


def test_email_endpoint_ingests_pasted_alert(client):
    body = {"sender": "Upwork <a@upwork.com>", "text": DIGEST}
    first = client.post("/alerts/email", json=body).json()
    again = client.post("/alerts/email", json=body).json()
    assert first["created"] == 1
    assert again["duplicates"] == 1


def test_email_endpoint_rejects_empty_text(client):
    assert client.post("/alerts/email", json={"text": ""}).status_code == 422
