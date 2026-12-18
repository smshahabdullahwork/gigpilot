from app.analysis.rubric import score_client_quality
from app.parsing.schema import ClientStats, ParsedJob


def _job(**client) -> ParsedJob:
    return ParsedJob(client=ClientStats(**client))


def test_great_client_scores_high():
    result = score_client_quality(
        _job(payment_verified=True, rating=4.9, reviews=40, total_spent=50_000, hires=60)
    )
    assert result.score == 10
    assert "payment verified" in result.reason


def test_mid_spend_gets_a_small_bonus():
    mid = score_client_quality(_job(total_spent=2_000))
    none = score_client_quality(_job(total_spent=500))
    assert mid.score == none.score + 0.5


def test_unverified_new_client_scores_low():
    result = score_client_quality(_job(payment_verified=False, total_spent=0))
    assert result.score == 1
    assert "payment not verified" in result.reason


def test_rating_without_reviews_is_ignored():
    assert score_client_quality(_job(payment_verified=True, rating=5.0, reviews=0)).score == 6.5


def test_poor_rating_pulls_score_down():
    good = score_client_quality(_job(payment_verified=True, rating=4.9, reviews=10)).score
    bad = score_client_quality(_job(payment_verified=True, rating=3.0, reviews=10)).score
    assert bad < good


def test_no_client_info_is_neutral():
    result = score_client_quality(ParsedJob())
    assert result.score == 5
    assert "unknown" in result.reason


def test_country_alone_is_not_a_signal():
    assert "unknown" in score_client_quality(_job(country="US")).reason
