import pytest

from app.config import Settings
from app.models import Job
from app.notifications.telegram import TelegramError
from app.services.app_settings import set_notifications_enabled
from app.services.notifications import notify_if_worthy


class FakeNotifier:
    def __init__(self, fail=False):
        self.sent = []
        self.fail = fail

    def send(self, text):
        if self.fail:
            raise TelegramError("down")
        self.sent.append(text)


ON = Settings(_env_file=None, telegram_enabled=True)


@pytest.fixture
def good_job(db):
    job = Job(raw_text="Great job", analysis={"overall": 9.0}, red_flags={"flags": []})
    db.add(job)
    db.commit()
    return job


def test_sends_once_and_marks_the_job(db, good_job):
    notifier = FakeNotifier()
    assert notify_if_worthy(db, good_job, ON, notifier) is True
    assert good_job.notified_at is not None and len(notifier.sent) == 1
    assert notify_if_worthy(db, good_job, ON, notifier) is False
    assert len(notifier.sent) == 1


def test_disabled_by_default(db, good_job):
    notifier = FakeNotifier()
    assert notify_if_worthy(db, good_job, Settings(_env_file=None), notifier) is False
    assert notifier.sent == []


def test_runtime_toggle_turns_it_on_and_off(db, good_job):
    notifier = FakeNotifier()
    set_notifications_enabled(db, False)
    assert notify_if_worthy(db, good_job, ON, notifier) is False
    set_notifications_enabled(db, True)
    assert notify_if_worthy(db, good_job, Settings(_env_file=None), notifier) is True


def test_no_notifier_means_no_alert(db, good_job):
    assert notify_if_worthy(db, good_job, ON, None) is False


def test_low_score_and_high_red_flag_are_not_sent(db):
    low = Job(raw_text="a", analysis={"overall": 5}, red_flags={"flags": []})
    scam = Job(
        raw_text="b",
        analysis={"overall": 9},
        red_flags={"flags": [{"code": "x", "severity": "high"}]},
    )
    db.add_all([low, scam])
    db.commit()
    notifier = FakeNotifier()
    assert notify_if_worthy(db, low, ON, notifier) is False
    assert notify_if_worthy(db, scam, ON, notifier) is False
    assert notifier.sent == []


def test_failed_send_is_swallowed_and_retried_later(db, good_job):
    assert notify_if_worthy(db, good_job, ON, FakeNotifier(fail=True)) is False
    assert good_job.notified_at is None
    assert notify_if_worthy(db, good_job, ON, FakeNotifier()) is True


def test_respects_a_custom_threshold(db, good_job):
    strict = Settings(_env_file=None, telegram_enabled=True, notify_min_score=9.5)
    assert notify_if_worthy(db, good_job, strict, FakeNotifier()) is False
