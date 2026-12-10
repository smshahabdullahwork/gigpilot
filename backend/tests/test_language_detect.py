import pytest

from app.language import Language, detect_language


@pytest.mark.parametrize(
    "text",
    [
        "Need a FastAPI developer to build a booking API for our startup.",
        "We want to do this to improve the app, and the budget is fixed.",
        "Looking for someone who can help me with my website",
        "",
        "12345 !!!",
    ],
)
def test_english(text):
    assert detect_language(text) is Language.ENGLISH


@pytest.mark.parametrize(
    "text",
    [
        "mujhe ek website banwani hai jo bohat jaldi ready ho",
        "Hamara kaam hai online store banana, aap kitne paisay lenge?",
        "client ko ye feature chahiye aur budget kam hai lekin kaam acha chahiye",
    ],
)
def test_roman_urdu(text):
    assert detect_language(text) is Language.ROMAN_URDU


def test_urdu_script():
    assert detect_language("مجھے ایک ویب سائٹ بنوانی ہے") is Language.URDU


def test_urdu_script_with_english_terms_is_still_urdu():
    assert detect_language("مجھے ایک FastAPI والا ڈویلپر چاہیے جو جلدی کام کرے") is Language.URDU


def test_one_roman_urdu_word_in_english_is_not_enough():
    assert (
        detect_language("Please send the budget, theek? We need a React app.") is Language.ENGLISH
    )
