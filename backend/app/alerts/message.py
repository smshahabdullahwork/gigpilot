import base64
from typing import Any

from app.alerts.html import extract_links, html_to_text
from app.alerts.schema import AlertEmail


def _decode(data: str) -> str:
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")


def _walk(part: dict[str, Any]):
    yield part
    for child in part.get("parts") or []:
        yield from _walk(child)


def _headers(payload: dict[str, Any]) -> dict[str, str]:
    return {h["name"].lower(): h["value"] for h in payload.get("headers", [])}


def email_from_gmail(message: dict[str, Any]) -> AlertEmail:
    """Turn a Gmail API `users.messages.get` (format=full) response into an AlertEmail."""
    payload = message.get("payload", {})
    headers = _headers(payload)
    plain: list[str] = []
    html: list[str] = []
    for part in _walk(payload):
        data = (part.get("body") or {}).get("data")
        if not data:
            continue
        mime = part.get("mimeType", "")
        if mime == "text/plain":
            plain.append(_decode(data))
        elif mime == "text/html":
            html.append(_decode(data))
    html_body = "\n".join(html)
    text = "\n".join(plain).strip() or html_to_text(html_body)
    return AlertEmail(
        id=message.get("id", ""),
        sender=headers.get("from", ""),
        subject=headers.get("subject", ""),
        text=text,
        html=html_body,
        links=extract_links(html_body),
    )
