from app.schemas.jobs import JobCreate
from app.seed import JOBS, NOTES


def test_every_seed_job_is_valid_input():
    for job in JOBS:
        JobCreate(raw_text=job.raw_text, url=job.url, title=job.title)


def test_seed_jobs_are_distinct():
    assert len({j.url for j in JOBS}) == len(JOBS)
    assert len({j.raw_text for j in JOBS}) == len(JOBS)


def test_seed_notes_have_unique_sources():
    assert len({n.source for n in NOTES}) == len(NOTES) >= 3
