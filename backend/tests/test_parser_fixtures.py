"""Real-looking postings run through the parser with a scripted fake LLM.

Each fixture holds the pasted text, the reply the fake LLM gives, what the regex pass
alone must find, and what the merged result must contain.
"""

import json
from pathlib import Path

import pytest

from app.llm import FakeProvider, LLMClient
from app.parsing.parser import parse_job

FIXTURES = sorted((Path(__file__).parent / "fixtures" / "jobs").glob("*.json"))


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _assert_subset(actual: dict, expected: dict, where: str = "") -> None:
    for key, value in expected.items():
        assert key in actual, f"missing {where}{key}"
        if isinstance(value, dict):
            _assert_subset(actual[key], value, f"{where}{key}.")
        else:
            assert actual[key] == value, f"{where}{key}: {actual[key]!r} != {value!r}"


@pytest.mark.parametrize("path", FIXTURES, ids=lambda p: p.stem)
def test_regex_pass_on_fixture(path):
    case = _load(path)
    outcome = parse_job(case["text"])
    _assert_subset(outcome.parsed.model_dump(mode="json"), case["regex_expected"])


@pytest.mark.parametrize("path", FIXTURES, ids=lambda p: p.stem)
def test_full_parse_on_fixture(path):
    case = _load(path)
    client = LLMClient("fake", "fixture", fake=FakeProvider([case["llm_reply"]]))
    outcome = parse_job(case["text"], client)
    assert outcome.used_llm, outcome.error
    parsed = outcome.parsed.model_dump(mode="json")
    exact = dict(case["regex_expected"])
    # The LLM may add skills, but the regex ones must survive the merge, in front.
    regex_skills = exact.pop("skills", [])
    assert parsed["skills"][: len(regex_skills)] == regex_skills
    _assert_subset(parsed, exact)
    _assert_subset(parsed, case["expected"])


def test_fixtures_exist():
    assert len(FIXTURES) >= 1
