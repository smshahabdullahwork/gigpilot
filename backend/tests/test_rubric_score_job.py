from app.analysis.rubric import score_job
from app.parsing.regex import regex_prepass

POSTING = """Senior FastAPI developer
Hourly: $40.00 - $60.00
Expert
Skills: FastAPI, PostgreSQL
Payment method verified
Proposals: Less than 5
"""


def test_score_job_combines_all_criteria():
    analysis = score_job(regex_prepass(POSTING), "FastAPI and PostgreSQL projects")
    assert analysis.budget.score >= 8
    assert analysis.competition.score == 10
    assert analysis.overall > 0
    assert set(analysis.model_dump()) >= {"skill_fit", "budget", "client_quality", "overall"}


def test_empty_job_is_neutral_everywhere():
    from app.parsing.schema import ParsedJob

    assert score_job(ParsedJob(), "").overall == 5.0
