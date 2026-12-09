import pytest

from app.redflags.rules import run_rules
from app.redflags.schema import Severity


def codes(text: str) -> set[str]:
    return {f.code for f in run_rules(text).flags}


@pytest.mark.parametrize(
    "text",
    [
        "Please message me on Telegram @hiringbot to start.",
        "Contact us via WhatsApp +1 555 0100 for details.",
        "Add my skype id live:abc to discuss",
    ],
)
def test_messaging_app_contact(text):
    assert "messaging_app_contact" in codes(text)


def test_evidence_is_the_surrounding_text():
    flag = run_rules("Great job. Reach out on Telegram today.").flags[0]
    assert "Telegram" in flag.evidence
    assert flag.severity == Severity.HIGH


def test_clean_posting_has_no_flags():
    assert codes("We need a FastAPI developer for a three month contract.") == set()
