import pytest
from pydantic import ValidationError

from app.analysis.schema import CRITERIA, WEIGHTS, CriterionScore, JobAnalysis


def _analysis(**scores: float) -> JobAnalysis:
    return JobAnalysis(**{n: CriterionScore(score=scores.get(n, 5), reason="r") for n in CRITERIA})


def test_weights_sum_to_one():
    assert sum(WEIGHTS.values()) == pytest.approx(1.0)


def test_overall_is_weighted_average():
    assert _analysis().overall == 5.0
    assert _analysis(skill_fit=10, budget=10, client_quality=10, competition=10).overall == 10.0
    assert _analysis(skill_fit=10, budget=0, client_quality=0, competition=0).overall == 4.0


def test_score_must_be_in_range():
    with pytest.raises(ValidationError):
        CriterionScore(score=11, reason="x")
    with pytest.raises(ValidationError):
        CriterionScore(score=-1, reason="x")


def test_overall_is_serialised():
    assert _analysis().model_dump()["overall"] == 5.0
