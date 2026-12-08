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
