import pytest
from sqlmodel import Session, create_engine, select

from app.db import init_db
from app.models import Job
from app.schemas.jobs import JobCreate
from app.services.jobs import ingest_job

TEXT = "Need a FastAPI developer to build a REST API for a booking app.\nBudget: $800"


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    init_db(engine)
    with Session(engine) as s:
        yield s


def test_ingest_creates_job_with_derived_fields(session):
    result = ingest_job(
        session, JobCreate(raw_text=TEXT, url="https://www.upwork.com/jobs/Api_~01abc/")
    )
    assert result.created
    job = result.job
    assert job.id is not None
    assert job.platform == "upwork"
    assert job.canonical_url == "https://upwork.com/jobs/~01abc"
    assert len(job.content_hash) == 64
    assert job.seen_count == 1


def test_ingest_respects_explicit_platform(session):
    job = ingest_job(session, JobCreate(raw_text=TEXT, platform="fiverr")).job
    assert job.platform == "fiverr"


def test_same_text_is_deduped_and_counted(session):
    first = ingest_job(session, JobCreate(raw_text=TEXT)).job
    again = ingest_job(session, JobCreate(raw_text="  " + TEXT.upper() + "\nPosted 3 hours ago"))
    assert not again.created
    assert again.job.id == first.id
    assert again.job.seen_count == 2
    assert len(session.exec(select(Job)).all()) == 1


def test_same_link_with_edited_text_is_deduped(session):
    url = "https://www.linkedin.com/jobs/view/python-dev-4012345678"
    first = ingest_job(session, JobCreate(raw_text=TEXT, url=url)).job
    edited = TEXT + "\nUpdate: remote friendly"
    again = ingest_job(
        session, JobCreate(raw_text=edited, url="linkedin.com/jobs/view/4012345678?trk=x")
    )
    assert not again.created and again.job.id == first.id


def test_duplicate_fills_in_missing_link(session):
    ingest_job(session, JobCreate(raw_text=TEXT))
    again = ingest_job(session, JobCreate(raw_text=TEXT, url="https://upwork.com/jobs/~01zz"))
    assert again.job.url == "https://upwork.com/jobs/~01zz"
    assert again.job.canonical_url == "https://upwork.com/jobs/~01zz"


def test_different_jobs_are_kept_apart(session):
    ingest_job(session, JobCreate(raw_text=TEXT))
    other = ingest_job(session, JobCreate(raw_text="Design a logo for a coffee shop brand please"))
    assert other.created
    assert len(session.exec(select(Job)).all()) == 2


def test_title_is_derived_from_first_line(session):
    job = ingest_job(session, JobCreate(raw_text="\n\n  Senior Django dev  \n" + TEXT)).job
    assert job.title == "Senior Django dev"


def test_explicit_title_wins(session):
    job = ingest_job(session, JobCreate(raw_text=TEXT, title="Booking API")).job
    assert job.title == "Booking API"


def test_long_first_line_is_cut_on_a_word():
    from app.services.jobs import TITLE_MAX, derive_title

    line = "Build " + "scalable " * 40
    title = derive_title(line)
    assert title.endswith("...")
    assert len(title) <= TITLE_MAX + 3
    assert "scalab..." not in title


def test_insert_race_returns_the_winning_row(session, monkeypatch):
    import app.services.jobs as svc

    winner = ingest_job(session, JobCreate(raw_text=TEXT)).job
    real = svc.find_duplicate
    calls = {"n": 0}

    def miss_first_time(*args):
        calls["n"] += 1
        return None if calls["n"] == 1 else real(*args)

    monkeypatch.setattr(svc, "find_duplicate", miss_first_time)
    again = ingest_job(session, JobCreate(raw_text=TEXT))
    assert not again.created
    assert again.job.id == winner.id
    assert again.job.seen_count == 2


def test_insert_race_reraises_unrelated_integrity_errors(session, monkeypatch):
    from sqlalchemy.exc import IntegrityError

    import app.services.jobs as svc

    ingest_job(session, JobCreate(raw_text=TEXT))
    monkeypatch.setattr(svc, "find_duplicate", lambda *a: None)
    with pytest.raises(IntegrityError):
        ingest_job(session, JobCreate(raw_text=TEXT))


def test_parse_and_store_saves_fields_and_upgrades_derived_title(session):
    from app.llm import FakeProvider, LLMClient
    from app.services.jobs import parse_and_store

    job = ingest_job(session, JobCreate(raw_text=TEXT)).job
    fake = FakeProvider(['{"title": "Booking REST API", "skills": ["FastAPI"]}'])
    outcome = parse_and_store(session, job, LLMClient("fake", "t", fake=fake))
    assert outcome.used_llm
    assert job.parsed["budget"] == {"type": "fixed", "min": 800, "max": 800, "currency": "USD"}
    assert job.parsed_with_llm and job.parsed_at is not None
    assert job.title == "Booking REST API"


def test_parse_and_store_keeps_explicit_title_and_works_without_llm(session):
    from app.services.jobs import parse_and_store

    job = ingest_job(session, JobCreate(raw_text=TEXT, title="My title")).job
    outcome = parse_and_store(session, job)
    assert not outcome.used_llm and not job.parsed_with_llm
    assert job.title == "My title"
    assert job.parsed["skills"] == ["FastAPI", "REST API"]
