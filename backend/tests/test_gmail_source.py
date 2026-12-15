import base64

import httpx
import pytest

from app.alerts.gmail import GmailError, GmailSource
from app.config import Settings

CREDS = {
    "gmail_client_id": "id",
    "gmail_client_secret": "secret",
    "gmail_refresh_token": "refresh",
}


def b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode()


def handler(request: httpx.Request) -> httpx.Response:
    url = str(request.url)
    if url.startswith("https://oauth2.googleapis.com/token"):
        return httpx.Response(200, json={"access_token": "tok"})
    assert request.headers["authorization"] == "Bearer tok"
    if url.endswith("/messages") or "/messages?" in url:
        assert request.url.params["maxResults"] == "25"
        return httpx.Response(200, json={"messages": [{"id": "a"}, {"id": "b"}]})
    if "/messages/a" in url:
        return httpx.Response(
            200,
            json={
                "id": "a",
                "payload": {
                    "headers": [{"name": "From", "value": "x@upwork.com"}],
                    "body": {"data": b64("job text")},
                    "mimeType": "text/plain",
                },
            },
        )
    return httpx.Response(404)


def source(**overrides):
    settings = Settings(_env_file=None, **{**CREDS, **overrides})
    return GmailSource(settings, httpx.Client(transport=httpx.MockTransport(handler)))


def test_fetches_and_decodes_messages_skipping_failures():
    emails = source().fetch()
    assert [e.id for e in emails] == ["a"]
    assert emails[0].text == "job text"


def test_requires_credentials():
    with pytest.raises(GmailError, match="GMAIL_REFRESH_TOKEN"):
        GmailSource(Settings(_env_file=None, gmail_client_id="x", gmail_client_secret="y"))


def test_token_failure_is_reported():
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(401)))
    with pytest.raises(GmailError, match="token refresh"):
        GmailSource(Settings(_env_file=None, **CREDS), client).fetch()
