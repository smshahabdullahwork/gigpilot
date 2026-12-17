from app.models import Job
from app.notifications.message import format_job_alert


def test_message_has_title_score_budget_platform_and_link():
    job = Job(
        raw_text="ignored",
        title="FastAPI backend",
        platform="upwork",
        url="https://upwork.com/jobs/1",
        analysis={"overall": 8.46},
        parsed={"budget": {"type": "hourly", "min": 30, "max": 50, "currency": "USD"}},
    )
    assert format_job_alert(job).splitlines() == [
        "New strong match: FastAPI backend",
        "Score: 8.5/10",
        "Budget: 30-50 USD/hr",
        "Platform: upwork",
        "https://upwork.com/jobs/1",
    ]


def test_title_falls_back_to_first_line_of_text():
    job = Job(raw_text="\nBuild a scraper\nmore text", analysis={"overall": 9})
    assert format_job_alert(job).splitlines()[0] == "New strong match: Build a scraper"


def test_fixed_budget_with_equal_bounds_shows_one_amount():
    job = Job(
        raw_text="x",
        parsed={"budget": {"type": "fixed", "min": 1500, "max": 1500, "currency": "USD"}},
    )
    assert "Budget: 1500 USD" in format_job_alert(job)


def test_missing_fields_are_left_out():
    text = format_job_alert(Job(raw_text="x"))
    assert text == "New strong match: x"


def test_long_titles_are_cut():
    text = format_job_alert(Job(raw_text="x", title="a" * 300))
    assert len(text.splitlines()[0]) == len("New strong match: ") + 120
