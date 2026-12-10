import pytest
from pydantic import ValidationError

from app.proposals.critique import Critique


def _c(**kw):
    base = dict(specificity=8, relevance=6, cliches=10, length=4)
    return Critique(**{**base, **kw})


def test_overall_is_the_mean():
    assert _c().overall == 7.0


def test_weakest_criterion():
    assert _c().weakest() == "length"


def test_scores_are_bounded():
    with pytest.raises(ValidationError):
        _c(relevance=11)
