import pytest

from app.analysis.rubric import score_competition
from app.parsing.schema import ParsedJob


@pytest.mark.parametrize(
    ("proposals", "expected"),
    [
        ("Less than 5", 10),
        ("5 to 10", 6),
        ("10 to 15", 5),
        ("20 to 50", 1),
        ("50+", 1),
    ],
)
def test_competition_bands(proposals, expected):
    assert score_competition(ParsedJob(proposals=proposals)).score == expected


def test_reason_quotes_the_source():
    assert "10 to 15" in score_competition(ParsedJob(proposals="10 to 15")).reason


def test_unknown_is_neutral():
    assert score_competition(ParsedJob()).score == 5
    assert score_competition(ParsedJob(proposals="many")).score == 5
