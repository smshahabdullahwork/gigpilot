from app.api.jobs import get_notifier
from app.notifications.telegram import TelegramError


class FakeNotifier:
    def __init__(self, fail=False):
        self.sent = []
        self.fail = fail

    def send(self, text):
        if self.fail:
            raise TelegramError("Telegram rejected the message (401)")
        self.sent.append(text)


def use(client, notifier):
    client.app.dependency_overrides[get_notifier] = lambda: notifier


def test_defaults_are_off_and_unconfigured(client):
    use(client, None)
    assert client.get("/settings/notifications").json() == {
        "enabled": False,
        "configured": False,
        "min_score": 8.0,
    }


def test_toggle_persists(client):
    use(client, FakeNotifier())
    resp = client.put("/settings/notifications", json={"enabled": True})
    assert resp.json()["enabled"] is True and resp.json()["configured"] is True
    assert client.get("/settings/notifications").json()["enabled"] is True
    client.put("/settings/notifications", json={"enabled": False})
    assert client.get("/settings/notifications").json()["enabled"] is False


def test_test_message_is_sent(client):
    notifier = FakeNotifier()
    use(client, notifier)
    assert client.post("/settings/notifications/test").status_code == 204
    assert len(notifier.sent) == 1


def test_test_message_without_config_is_a_conflict(client):
    use(client, None)
    assert client.post("/settings/notifications/test").status_code == 409


def test_test_message_failure_is_a_bad_gateway(client):
    use(client, FakeNotifier(fail=True))
    resp = client.post("/settings/notifications/test")
    assert resp.status_code == 502 and "401" in resp.json()["detail"]
