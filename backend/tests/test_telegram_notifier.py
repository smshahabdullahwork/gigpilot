import json

import httpx
import pytest

from app.config import Settings
from app.notifications.telegram import TelegramError, TelegramNotifier

CREDS = {"telegram_bot_token": "123:abc", "telegram_chat_id": "42"}


def make(handler, **overrides):
    settings = Settings(_env_file=None, **{**CREDS, **overrides})
    return TelegramNotifier(settings, httpx.Client(transport=httpx.MockTransport(handler)))


def test_sends_text_to_the_configured_chat():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"ok": True})

    make(handler).send("hello")
    assert seen["url"] == "https://api.telegram.org/bot123:abc/sendMessage"
    assert seen["body"]["chat_id"] == "42" and seen["body"]["text"] == "hello"


def test_missing_credentials_are_named():
    with pytest.raises(TelegramError, match="TELEGRAM_BOT_TOKEN"):
        TelegramNotifier(Settings(_env_file=None, telegram_chat_id="42"))


def test_rejected_message_raises_without_leaking_the_token():
    notifier = make(lambda request: httpx.Response(401, json={"ok": False}))
    with pytest.raises(TelegramError, match="401") as err:
        notifier.send("x")
    assert "123:abc" not in str(err.value)


def test_network_failure_becomes_telegram_error():
    def handler(request):
        raise httpx.ConnectError("boom", request=request)

    with pytest.raises(TelegramError, match="ConnectError"):
        make(handler).send("x")
