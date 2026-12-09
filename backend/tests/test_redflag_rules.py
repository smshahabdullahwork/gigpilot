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


@pytest.mark.parametrize(
    "text",
    [
        "We can pay outside of Upwork to save fees.",
        "Email me at hiring.team99@gmail.com with your CV.",
        "This is an off-platform arrangement.",
    ],
)
def test_off_platform_contact(text):
    assert "off_platform_contact" in codes(text)


@pytest.mark.parametrize(
    "text",
    [
        "A refundable registration fee of $50 is required.",
        "You must pay a small deposit upfront.",
        "Purchase your own laptop and we will reimburse you.",
    ],
)
def test_upfront_payment(text):
    assert "upfront_payment" in codes(text)


def test_getting_paid_in_advance_is_not_flagged():
    assert "upfront_payment" not in codes("We pay a deposit upfront to the freelancer.")


@pytest.mark.parametrize(
    "text",
    [
        "Applicants do a free test project first.",
        "Work is done without payment during the trial week.",
        "Complete a short test task before we proceed.",
    ],
)
def test_unpaid_test(text):
    assert "unpaid_test" in codes(text)


@pytest.mark.parametrize(
    "text",
    ["We pay in USDT.", "Paid via Bitcoin wallet.", "Payment by Amazon gift cards."],
)
def test_crypto_payment(text):
    assert "crypto_payment" in codes(text)


@pytest.mark.parametrize(
    "text",
    [
        "Send a photo of your passport to be verified.",
        "Please share your bank account details so we can set up payroll.",
        "Attach your CNIC and a selfie with it.",
    ],
)
def test_sensitive_info_request(text):
    assert "sensitive_info_request" in codes(text)


@pytest.mark.parametrize(
    "text",
    [
        "Easy money from home, start today.",
        "Earn $500 per day typing data.",
        "Guaranteed income every week.",
    ],
)
def test_too_good_to_be_true(text):
    assert "too_good_to_be_true" in codes(text)


def test_urgency_pressure_is_low_severity():
    flag = run_rules("Need this done ASAP, apply right now.").flags[0]
    assert flag.code == "urgency_pressure"
    assert flag.severity == Severity.LOW


def test_evidence_is_the_surrounding_text():
    flag = run_rules("Great job. Reach out on Telegram today.").flags[0]
    assert "Telegram" in flag.evidence
    assert flag.severity == Severity.HIGH


def test_clean_posting_has_no_flags():
    assert codes("We need a FastAPI developer for a three month contract.") == set()
