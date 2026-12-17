from pathlib import Path

import sqlalchemy as sa
from alembic import command
from alembic.config import Config

from app.models import AppSetting

BACKEND = Path(__file__).resolve().parents[1]


def test_setting_round_trips(db):
    db.add(AppSetting(key="k", value="v"))
    db.commit()
    assert db.get(AppSetting, "k").value == "v"


def test_migration_creates_the_table_matching_the_model(monkeypatch, tmp_path):
    url = f"sqlite:///{(tmp_path / 's.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "migrations"))
    command.upgrade(cfg, "head")
    engine = sa.create_engine(url)
    cols = {c["name"] for c in sa.inspect(engine).get_columns("app_setting")}
    assert cols == set(AppSetting.__table__.columns.keys())
    command.downgrade(cfg, "0009")
    assert "app_setting" not in sa.inspect(engine).get_table_names()
    engine.dispose()
