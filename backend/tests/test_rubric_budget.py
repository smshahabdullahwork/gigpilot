import pytest

from app.analysis.rubric import score_budget
from app.parsing.schema import Budget, ParsedJob


def _job(type_: str, lo: float | None, hi: float | None, currency: str = "USD") -> ParsedJob:
    return ParsedJob(budget=Budget(type=type_, min=lo, max=hi, currency=currency))


@pytest.mark.parametrize(
    ("job", "expected"),
    [
        (_job("hourly", 5, 8), 2),
        (_job("hourly", 25, 35), 6),
        (_job("hourly", 80, 100), 10),
        (_job("fixed", 50, 50), 1),
        (_job("fixed", 400, 1000), 5),
        (_job("fixed", 20000, None), 10),
    ],
)
def test_bands(job, expected):
    assert score_budget(job).score == expected


def test_reason_mentions_amount_and_verdict():
    result = score_budget(_job("hourly", 40, 60))
    assert "50 USD/hr" in result.reason
    assert "strong" in result.reason


def test_missing_budget_is_neutral():
    assert score_budget(ParsedJob()).score == 5
    assert score_budget(_job("fixed", None, None)).score == 5


def test_non_usd_is_flagged():
    assert "assume USD" in score_budget(_job("fixed", 500, 500, "GBP")).reason
