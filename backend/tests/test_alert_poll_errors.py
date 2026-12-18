from sqlmodel import Session, create_engine, select

import app.alerts.poll as poll_module
from app.alerts.poll import poll_alerts
from app.alerts.schema import AlertEmail
from app.alerts.source import FakeAlertSource
from app.db import init_db
from app.models import Job


def test_unparseable_email_is_skipped_not_fatal(monkeypatch):
    def broken(_email):
        raise ValueError("garbled")

    monkeypatch.setattr(poll_module, "parse_alert", broken)
    engine = create_engine("sqlite://")
    init_db(engine)
    with Session(engine) as session:
        source = FakeAlertSource([AlertEmail(id="1", text="anything")])
        result = poll_alerts(session, source)
        assert (result.emails, result.found, result.skipped_emails) == (1, 0, 1)
        assert session.exec(select(Job)).first() is None
