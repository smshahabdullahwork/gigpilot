from sqlmodel import Session, SQLModel, create_engine, select

from app.db import init_db
from app.models import Client, Job, ProfileItem, Proposal


def test_models_roundtrip():
    engine = create_engine("sqlite://")
    init_db(engine)
    with Session(engine) as s:
        c = Client(name="Acme", payment_verified=True)
        s.add(c)
        s.commit()
        j = Job(raw_text="Need a FastAPI dev", client_id=c.id, content_hash="h1")
        s.add(j)
        s.add(ProfileItem(kind="project", title="P", content="x"))
        s.commit()
        s.add(Proposal(job_id=j.id, body="Hi"))
        s.commit()
        assert s.exec(select(Proposal)).one().status == "draft"
        assert s.exec(select(Job)).one().client_id == c.id
    assert {"job", "client", "proposal", "profileitem"} <= set(SQLModel.metadata.tables)


def test_get_session_and_engine(monkeypatch, tmp_path):
    from app.db import get_engine, get_session

    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 't.db'}")
    get_engine.cache_clear()
    try:
        init_db()
        session = next(get_session())
        assert session.exec(select(Job)).all() == []
        session.close()
    finally:
        get_engine.cache_clear()
