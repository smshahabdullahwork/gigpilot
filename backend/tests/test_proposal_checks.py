from app.proposals.checks import cliche_score, find_cliches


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
