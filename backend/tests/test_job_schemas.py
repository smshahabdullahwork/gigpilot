import pytest
from pydantic import ValidationError

from app.schemas.jobs import MAX_JOB_TEXT, JobCreate


def test_job_create_strips_and_blanks():
    job = JobCreate(raw_text="   Need a FastAPI developer for an API   ", url="  ", title=" ")
    assert job.raw_text == "Need a FastAPI developer for an API"
    assert job.url is None and job.title is None


@pytest.mark.parametrize("text", ["", "   ", "too short"])
def test_job_create_rejects_thin_text(text):
    with pytest.raises(ValidationError):
        JobCreate(raw_text=text)


def test_job_create_rejects_huge_text():
    with pytest.raises(ValidationError):
        JobCreate(raw_text="x" * (MAX_JOB_TEXT + 1))


def test_job_create_rejects_unknown_platform():
    with pytest.raises(ValidationError):
        JobCreate(raw_text="Need a FastAPI developer for an API", platform="myspace")


def test_proposal_update_strips_and_rejects_blank():
    from app.schemas.proposals import ProposalUpdate

    assert ProposalUpdate(body="  hi  ").body == "hi"
    with pytest.raises(ValueError):
        ProposalUpdate(body="   ")
