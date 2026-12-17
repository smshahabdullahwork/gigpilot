from pathlib import Path

import sqlalchemy as sa
from alembic import command
from alembic.config import Config

BACKEND = Path(__file__).resolve().parents[1]


def _config(url: str) -> Config:
    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "migrations"))
    return cfg


def test_migrations_upgrade_keep_existing_jobs_and_downgrade(monkeypatch, tmp_path):
    url = f"sqlite:///{(tmp_path / 'm.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = _config(url)

    command.upgrade(cfg, "0001")
    engine = sa.create_engine(url)
    with engine.begin() as conn:
        conn.execute(
            sa.text("INSERT INTO job (raw_text, created_at) VALUES ('old job', CURRENT_TIMESTAMP)")
        )

    command.upgrade(cfg, "head")
    with engine.connect() as conn:
        row = conn.execute(
            sa.text("SELECT seen_count, last_seen_at, parsed, parsed_with_llm FROM job")
        ).one()
    assert row.seen_count == 1 and row.last_seen_at is not None
    assert row.parsed is None and not row.parsed_with_llm
    indexes = {i["name"] for i in sa.inspect(engine).get_indexes("job")}
    assert {"ix_job_platform", "ix_job_created_at", "ix_job_canonical_url"} <= indexes

    command.downgrade(cfg, "base")
    assert "job" not in sa.inspect(engine).get_table_names()
    engine.dispose()


def test_proposal_critique_columns_default_for_old_rows(monkeypatch, tmp_path):
    url = f"sqlite:///{(tmp_path / 'p.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = _config(url)

    command.upgrade(cfg, "0006")
    engine = sa.create_engine(url)
    with engine.begin() as conn:
        conn.execute(
            sa.text("INSERT INTO job (raw_text, created_at) VALUES ('j', CURRENT_TIMESTAMP)")
        )
        conn.execute(
            sa.text(
                "INSERT INTO proposal (job_id, body, status, created_at) "
                "VALUES (1, 'b', 'draft', CURRENT_TIMESTAMP)"
            )
        )

    command.upgrade(cfg, "0007")
    with engine.connect() as conn:
        row = conn.execute(sa.text("SELECT critique, first_score, revisions FROM proposal")).one()
    assert row.critique is None and row.first_score is None and row.revisions == 0

    command.downgrade(cfg, "0006")
    cols = {c["name"] for c in sa.inspect(engine).get_columns("proposal")}
    assert not {"critique", "first_score", "revisions"} & cols
    engine.dispose()


def test_status_times_stay_empty_for_old_proposals(monkeypatch, tmp_path):
    url = f"sqlite:///{(tmp_path / 't.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = _config(url)

    command.upgrade(cfg, "0007")
    engine = sa.create_engine(url)
    with engine.begin() as conn:
        conn.execute(
            sa.text("INSERT INTO job (raw_text, created_at) VALUES ('j', CURRENT_TIMESTAMP)")
        )
        conn.execute(
            sa.text(
                "INSERT INTO proposal (job_id, body, status, created_at) "
                "VALUES (1, 'b', 'sent', CURRENT_TIMESTAMP)"
            )
        )

    command.upgrade(cfg, "0008")
    with engine.connect() as conn:
        row = conn.execute(sa.text("SELECT sent_at, replied_at, closed_at FROM proposal")).one()
    assert tuple(row) == (None, None, None)

    command.downgrade(cfg, "0007")
    cols = {c["name"] for c in sa.inspect(engine).get_columns("proposal")}
    assert not {"sent_at", "replied_at", "closed_at"} & cols
    engine.dispose()


def test_job_notified_at_is_empty_for_old_jobs(monkeypatch, tmp_path):
    url = f"sqlite:///{(tmp_path / 'n.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = _config(url)

    command.upgrade(cfg, "0010")
    engine = sa.create_engine(url)
    with engine.begin() as conn:
        conn.execute(
            sa.text("INSERT INTO job (raw_text, created_at) VALUES ('j', CURRENT_TIMESTAMP)")
        )

    command.upgrade(cfg, "0011")
    with engine.connect() as conn:
        assert conn.execute(sa.text("SELECT notified_at FROM job")).scalar() is None

    command.downgrade(cfg, "0010")
    assert "notified_at" not in {c["name"] for c in sa.inspect(engine).get_columns("job")}
    engine.dispose()


def test_migrated_proposal_table_matches_the_model(monkeypatch, tmp_path):
    from app.models import Proposal

    url = f"sqlite:///{(tmp_path / 'c.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    command.upgrade(_config(url), "head")
    engine = sa.create_engine(url)
    migrated = {c["name"] for c in sa.inspect(engine).get_columns("proposal")}
    assert migrated == set(Proposal.__table__.columns.keys())
    engine.dispose()
