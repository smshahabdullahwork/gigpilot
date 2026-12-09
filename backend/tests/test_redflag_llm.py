import json

import pytest

from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.parsing.llm import ParseError
from app.redflags.llm import llm_flags
from app.redflags.schema import Severity


def _client(reply: str) -> LLMClient:
    return LLMClient("fake", "m", fake=FakeProvider([reply]), max_retries=1)


def test_parses_flags_from_reply():
    reply = json.dumps(
        {
            "flags": [
                {
                    "code": "Fake Company",
                    "severity": "HIGH",
                    "reason": "Claims to be Google.",
                    "evidence": "we are Google",
                }
            ]
        }
    )
    [flag] = llm_flags("we are Google, hire now", _client(reply))
    assert flag.code == "fake_company"
    assert flag.severity == Severity.HIGH
    assert flag.source == "llm"


def test_unknown_severity_defaults_to_medium():
    reply = '{"flags": [{"code": "x", "severity": "scary", "reason": "r"}]}'
    assert llm_flags("t", _client(reply))[0].severity == Severity.MEDIUM


def test_skips_malformed_items():
    reply = '{"flags": ["oops", {"code": "", "reason": "r"}, {"code": "ok", "reason": "r"}]}'
    assert [f.code for f in llm_flags("t", _client(reply))] == ["ok"]


def test_empty_flags_list():
    assert llm_flags("t", _client('```json\n{"flags": []}\n```')) == []


def test_reply_without_flags_raises():
    with pytest.raises(ParseError):
        llm_flags("t", _client('{"other": 1}'))
