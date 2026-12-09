import json
from pathlib import Path

import pytest

from app.redflags.rules import run_rules

FIXTURES = Path(__file__).parent / "fixtures" / "redflags"


def load(name: str) -> list[dict]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", load("clean.json"), ids=lambda c: c["name"])
def test_clean_fixture_has_no_flags(case):
    flags = run_rules(case["text"]).flags
    assert flags == [], [f.code for f in flags]


@pytest.mark.parametrize("case", load("scams.json"), ids=lambda c: c["name"])
def test_scam_fixture_is_flagged(case):
    report = run_rules(case["text"])
    assert {f.code for f in report.flags} >= set(case["codes"])
    assert report.max_severity == case["severity"]
