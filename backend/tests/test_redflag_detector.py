from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.redflags.detector import detect_red_flags
from app.redflags.schema import Severity

SCAMMY = "Urgent! Message us on Telegram. Pay in USDT."


def _client(reply: str) -> tuple[LLMClient, FakeProvider]:
    fake = FakeProvider([reply])
    return LLMClient("fake", "m", fake=fake, max_retries=1), fake


def test_rules_only_without_client():
    report = detect_red_flags(SCAMMY)
    assert {f.code for f in report.flags} >= {"messaging_app_contact", "crypto_payment"}
    assert report.max_severity == Severity.HIGH


def test_llm_adds_new_flags_and_sorts_by_severity():
    client, _ = _client('{"flags": [{"code": "fake_brand", "severity": "high", "reason": "r"}]}')
    report = detect_red_flags("Nice job, we are Amazon.", client)
    assert [f.code for f in report.flags] == ["fake_brand"]
    assert report.flags[0].source == "llm"


def test_rule_flag_wins_over_llm_duplicate():
    client, _ = _client(
        '{"flags": [{"code": "crypto_payment", "severity": "low", "reason": "llm"}]}'
    )
    flags = [f for f in detect_red_flags(SCAMMY, client).flags if f.code == "crypto_payment"]
    assert len(flags) == 1
    assert flags[0].source == "rules"


def test_llm_failure_keeps_rule_flags():
    client, _ = _client("not json at all")
    report = detect_red_flags(SCAMMY, client)
    assert any(f.code == "messaging_app_contact" for f in report.flags)


def test_clean_posting_stays_clean():
    client, _ = _client('{"flags": []}')
    assert detect_red_flags("Build a REST API in FastAPI.", client).flags == []
