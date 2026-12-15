import httpx

from app.alerts.message import email_from_gmail
from app.alerts.schema import AlertEmail
from app.config import Settings

TOKEN_URL = "https://oauth2.googleapis.com/token"
API_URL = "https://gmail.googleapis.com/gmail/v1/users/me"


class GmailError(RuntimeError):
    """Gmail is not configured or rejected a request."""


class GmailSource:
    """Reads alert emails with a refresh token obtained once via the OAuth consent flow."""

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        missing = [
            name
            for name in ("gmail_client_id", "gmail_client_secret", "gmail_refresh_token")
            if not getattr(settings, name)
        ]
        if missing:
            raise GmailError(f"missing settings: {', '.join(m.upper() for m in missing)}")
        self.settings = settings
        self.client = client or httpx.Client(timeout=20)

    def _access_token(self) -> str:
        res = self.client.post(
            TOKEN_URL,
            data={
                "client_id": self.settings.gmail_client_id,
                "client_secret": self.settings.gmail_client_secret,
                "refresh_token": self.settings.gmail_refresh_token,
                "grant_type": "refresh_token",
            },
        )
        if res.status_code != 200:
            raise GmailError(f"token refresh failed ({res.status_code})")
        return res.json()["access_token"]

    def fetch(self) -> list[AlertEmail]:
        headers = {"Authorization": f"Bearer {self._access_token()}"}
        listing = self.client.get(
            f"{API_URL}/messages",
            headers=headers,
            params={"q": self.settings.gmail_query, "maxResults": self.settings.gmail_max_messages},
        )
        if listing.status_code != 200:
            raise GmailError(f"listing messages failed ({listing.status_code})")
        emails = []
        for ref in listing.json().get("messages", []):
            res = self.client.get(
                f"{API_URL}/messages/{ref['id']}", headers=headers, params={"format": "full"}
            )
            if res.status_code == 200:
                emails.append(email_from_gmail(res.json()))
        return emails
