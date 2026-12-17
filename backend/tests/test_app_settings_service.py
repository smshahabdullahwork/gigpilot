from app.config import Settings
from app.services.app_settings import notifications_enabled, set_notifications_enabled


def test_env_setting_applies_until_toggled(db):
    assert notifications_enabled(db, Settings(_env_file=None, telegram_enabled=True)) is True
    assert notifications_enabled(db, Settings(_env_file=None)) is False


def test_toggle_overrides_env_both_ways(db):
    on = Settings(_env_file=None, telegram_enabled=True)
    off = Settings(_env_file=None)
    set_notifications_enabled(db, False)
    assert notifications_enabled(db, on) is False
    set_notifications_enabled(db, True)
    assert notifications_enabled(db, off) is True
