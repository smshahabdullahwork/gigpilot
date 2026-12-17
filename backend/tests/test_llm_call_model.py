from pathlib import Path

import sqlalchemy as sa
from alembic import command
from alembic.config import Config

from app.models import LLMCacheEntry, LLMCall

BACKEND = Path(__file__).resolve().parents[1]


def test_call_and_cache_rows_round_trip(db):
    db.add(LLMCall(model="fake/m", prompt_tokens=10, completion_tokens=5, cost_usd=0.001))
    db.add(LLMCacheEntry(key="k", text="answer"))
    db.commit()
    call = db.get(LLMCall, 1)
    assert call.cached is False and call.created_at is not None
    assert db.get(LLMCacheEntry, "k").text == "answer"


def test_migration_matches_the_models(monkeypatch, tmp_path):
    url = f"sqlite:///{(tmp_path / 'l.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "migrations"))
    command.upgrade(cfg, "head")
    engine = sa.create_engine(url)
    inspector = sa.inspect(engine)
    for model, table in ((LLMCall, "llm_call"), (LLMCacheEntry, "llm_cache_entry")):
        assert {c["name"] for c in inspector.get_columns(table)} == set(
            model.__table__.columns.keys()
        )
    command.downgrade(cfg, "0011")
    assert not {"llm_call", "llm_cache_entry"} & set(sa.inspect(engine).get_table_names())
    engine.dispose()
