from typing import Protocol

from app.alerts.schema import AlertEmail


class AlertSource(Protocol):
    """Anything that can hand over recent job-alert emails."""

    def fetch(self) -> list[AlertEmail]: ...


class FakeAlertSource:
    """In-memory source for tests and demo mode."""

    def __init__(self, emails: list[AlertEmail] | None = None) -> None:
        self.emails = list(emails or [])

    def fetch(self) -> list[AlertEmail]:
        return list(self.emails)
