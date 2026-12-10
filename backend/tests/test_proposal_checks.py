from app.proposals.checks import (
    cliche_score,
    find_cliches,
    job_terms,
    length_score,
    relevance_score,
    specificity_score,
    word_count,
)
from app.proposals.schema import ProposalDraft


def _draft(**kw):
    base = dict(hook="h", proof="p", plan="l", question="q")
    return ProposalDraft(**{**base, **kw})


def test_specificity_full_marks():
    d = _draft(
        hook="Your FastAPI booking API needs safe retries.",
        proof="I cut checkout errors 40% on a shop API.",
        plan="Audit the webhooks. Add idempotency keys. Load test.",
        question="Which payment provider sends the booking webhooks today?",
    )
    assert specificity_score(d, ["fastapi", "booking"]) == 10


def test_generic_draft_scores_low():
    d = _draft(hook="Hello there", proof="I am good", plan="I will do it", question="Ok?")
    assert specificity_score(d, ["fastapi"]) == 0


def _words(n: int) -> str:
    return " ".join(["word"] * n)


def test_word_count():
    assert word_count("one  two\nthree") == 3


def test_length_within_limit_is_ten():
    assert length_score(_words(100), 150) == 10
    assert length_score(_words(150), 150) == 10


def test_length_over_limit_loses_points():
    assert length_score(_words(165), 150) == 8  # 10% over
    assert length_score(_words(400), 150) == 0


def test_length_far_too_short_loses_points():
    assert length_score(_words(26), 150) == 5  # about half of the 52-word floor
    assert length_score("", 150) == 0


def test_finds_stock_phrases():
    text = "Dear Sir, I am writing to apply. I'm a team player."
    assert find_cliches(text) == ["i am writing to apply", "dear sir", "team player"]


def test_curly_apostrophe_is_matched():
    assert find_cliches("I’m a perfect fit for this") == [
        "i'm a perfect fit",
        "perfect fit for",
    ]


def test_clean_text_scores_ten():
    assert cliche_score("Your booking API needs idempotent webhooks.") == 10


def test_score_drops_and_floors_at_zero():
    assert cliche_score("Dear Sir, hardworking team player") == 1
    assert cliche_score("dear sir hardworking team player passionate about highly motivated") == 0


def test_job_terms_put_skills_first():
    terms = job_terms("API dev", "Need FastAPI and PostgreSQL. Booking booking booking system.")
    assert terms[:2] == ["fastapi", "postgresql"]
    assert "booking" in terms


def test_job_terms_ignore_stopwords_and_cap():
    assert "looking" not in job_terms(None, "looking looking looking someone zebra zebra")
    many = " ".join(f"alpha{c}word" for c in "abcdefghijkl")
    assert len(job_terms(None, many)) <= 8


def test_relevance_counts_mentioned_terms():
    terms = ["fastapi", "postgresql", "booking", "webhooks", "stripe"]
    assert relevance_score("FastAPI booking flow with Stripe webhooks", terms) == 8
    assert relevance_score("I do many things", terms) == 0
    assert relevance_score("anything", []) == 10
