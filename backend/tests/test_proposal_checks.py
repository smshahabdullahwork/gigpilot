from app.proposals.checks import cliche_score, find_cliches, length_score, word_count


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
