import pytest
from pydantic import ValidationError

from app.parsing.schema import Budget, ClientStats, ParsedJob


def test_parsed_job_defaults_are_empty():
    job = ParsedJob()
    assert job.budget is None
    assert job.skills == []
    assert job.client == ClientStats()


def test_budget_swaps_reversed_range():
    b = Budget(type="hourly", min=40, max=25)
    assert (b.min, b.max) == (25, 40)
    assert b.currency == "USD"


def test_parsed_job_validates_ranges():
    with pytest.raises(ValidationError):
        ClientStats(rating=7)
    with pytest.raises(ValidationError):
        Budget(type="fixed", min=-5)
    with pytest.raises(ValidationError):
        ParsedJob(level="guru")


def test_parsed_job_round_trips_json():
    job = ParsedJob(
        title="API work",
        budget=Budget(type="fixed", min=500, max=500),
        skills=["Python"],
        level="expert",
        client=ClientStats(payment_verified=True, rating=4.9),
    )
    assert ParsedJob.model_validate_json(job.model_dump_json()) == job
