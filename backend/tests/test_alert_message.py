import base64

from app.alerts.message import email_from_gmail


def b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode().rstrip("=")


def message(parts, headers=None):
    return {
        "id": "m1",
        "payload": {
            "mimeType": "multipart/alternative",
            "headers": headers
            or [
                {"name": "From", "value": "Upwork <donotreply@upwork.com>"},
                {"name": "Subject", "value": "New jobs for you"},
            ],
            "parts": parts,
        },
    }


def test_reads_headers_and_plain_text():
    msg = message([{"mimeType": "text/plain", "body": {"data": b64("Hello job £20")}}])
    email = email_from_gmail(msg)
    assert email.id == "m1"
    assert email.sender == "Upwork <donotreply@upwork.com>"
    assert email.subject == "New jobs for you"
    assert email.text == "Hello job £20"


def test_falls_back_to_html_and_collects_links():
    html = '<p>Scraper</p><a href="https://www.upwork.com/jobs/~01">View</a>'
    msg = message([{"mimeType": "text/html", "body": {"data": b64(html)}}])
    email = email_from_gmail(msg)
    assert "Scraper" in email.text
    assert email.links == ["https://www.upwork.com/jobs/~01"]


def test_finds_nested_parts():
    inner = {
        "mimeType": "multipart/alternative",
        "parts": [{"mimeType": "text/plain", "body": {"data": b64("nested body")}}],
    }
    email = email_from_gmail(message([inner]))
    assert email.text == "nested body"


def test_empty_message_does_not_crash():
    email = email_from_gmail({"id": "x"})
    assert email.id == "x"
    assert email.text == ""
