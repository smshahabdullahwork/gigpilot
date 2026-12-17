from sqlmodel import Session

from app.config import Settings
from app.models import AppSetting

NOTIFICATIONS_KEY = "notifications_enabled"


def notifications_enabled(session: Session, settings: Settings) -> bool:
    """The dashboard toggle wins; until it is touched the env setting decides."""
    row = session.get(AppSetting, NOTIFICATIONS_KEY)
    if row is None:
        return settings.telegram_enabled
    return row.value == "true"


def set_notifications_enabled(session: Session, enabled: bool) -> None:
    value = "true" if enabled else "false"
    row = session.get(AppSetting, NOTIFICATIONS_KEY)
    if row is None:
        session.add(AppSetting(key=NOTIFICATIONS_KEY, value=value))
    else:
        row.value = value
        session.add(row)
    session.commit()
