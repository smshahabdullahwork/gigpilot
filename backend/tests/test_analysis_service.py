from app.models import Job, ProfileItem
from app.schemas.jobs import JobRead
from app.services.analysis import analyze_and_store, load_profile_text

POSTING = "Need a FastAPI developer\nFixed price: $800\nSkills: FastAPI, Rust\nProposals: 5 to 10"


def _job(db, parsed=None) -> Job:
    job = Job(raw_text=POSTING, parsed=parsed)
    db.add(job)
    db.commit()
    return job


def test_profile_text_joins_items(db):
    db.add(ProfileItem(kind="note", title="a", content="alpha"))
    db.add(ProfileItem(kind="note", title="b", content="beta"))
    db.commit()
    assert load_profile_text(db).split("\n") == ["alpha", "beta"]


def test_analyze_parses_scores_and_saves(db):
    db.add(ProfileItem(kind="note", title="a", content="Shipped FastAPI services"))
    db.commit()
    job = analyze_and_store(db, _job(db))
    assert job.parsed["skills"] == ["FastAPI", "Rust"]
    assert job.analysis["skill_fit"]["score"] == 5
    assert job.analyzed_at is not None
    assert JobRead.model_validate(job).analysis.overall == job.analysis["overall"]


def test_analyze_reuses_stored_parse(db):
    job = analyze_and_store(db, _job(db, parsed={"skills": ["Go"]}))
    assert job.parsed == {"skills": ["Go"]}
    assert (
        "Go" in job.analysis["skill_fit"]["reason"]
        or "portfolio" in job.analysis["skill_fit"]["reason"]
    )
