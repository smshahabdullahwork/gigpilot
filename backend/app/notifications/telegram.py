import httpx

from app.config import Settings

API_URL = "https://api.telegram.org"


class TelegramError(RuntimeError):
    """Telegram is not configured or rejected the message."""


class TelegramNotifier:
    """Sends plain-text messages to one chat through the Bot API."""

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        missing = [
            name
            for name in ("telegram_bot_token", "telegram_chat_id")
            if not getattr(settings, name)
        ]
        if missing:
            raise TelegramError(f"missing settings: {', '.join(m.upper() for m in missing)}")
        self.settings = settings
        self.client = client or httpx.Client(timeout=10)

    def send(self, text: str) -> None:
        try:
            res = self.client.post(
                f"{API_URL}/bot{self.settings.telegram_bot_token}/sendMessage",
                json={
                    "chat_id": self.settings.telegram_chat_id,
                    "text": text,
                    "disable_web_page_preview": True,
                },
            )
        except httpx.HTTPError as exc:
            raise TelegramError(f"could not reach Telegram: {type(exc).__name__}") from exc
        if res.status_code != 200:
            raise TelegramError(f"Telegram rejected the message ({res.status_code})")
