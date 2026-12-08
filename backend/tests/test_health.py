from app.config import get_settings
from app.db import get_engine


def test_health_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["version"] == get_settings().version


def test_cors_allows_dashboard_origin(client):
    resp = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert resp.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_startup_creates_tables_when_enabled(monkeypatch, tmp_path):
    import sqlalchemy as sa
    from fastapi.testclient import TestClient

    from app.main import create_app

    db_file = tmp_path / "boot.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    get_settings.cache_clear()
    get_engine.cache_clear()
    try:
        with TestClient(create_app()) as c:
            assert c.get("/health").status_code == 200
        assert "job" in sa.inspect(get_engine()).get_table_names()
    finally:
        get_engine().dispose()
        get_engine.cache_clear()
