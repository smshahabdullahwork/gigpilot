from app.models import Job
from app.notifications.rules import has_high_red_flag, is_worth_alerting


def make_job(overall=9.0, severities=()):
    return Job(
        raw_text="x",
        analysis={"overall": overall} if overall is not None else None,
        red_flags={"flags": [{"code": "c", "severity": s} for s in severities]},
    )


def test_high_score_clean_job_is_worth_alerting():
    assert is_worth_alerting(make_job(9.0), 8.0)


def test_score_exactly_at_threshold_counts():
    assert is_worth_alerting(make_job(8.0), 8.0)


def test_low_score_is_skipped():
    assert not is_worth_alerting(make_job(7.9), 8.0)


def test_unanalysed_job_is_skipped():
    assert not is_worth_alerting(make_job(None), 8.0)


def test_high_red_flag_blocks_the_alert():
    assert not is_worth_alerting(make_job(9.5, ["high"]), 8.0)


def test_low_and_medium_flags_do_not_block():
    assert is_worth_alerting(make_job(9.0, ["low", "medium"]), 8.0)


def test_red_flags_missing_entirely():
    job = Job(raw_text="x", analysis={"overall": 9})
    assert not has_high_red_flag(job)
    assert is_worth_alerting(job, 8.0)
