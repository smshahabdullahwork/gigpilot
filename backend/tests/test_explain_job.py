import json

import pytest

from app.language.explain import ExplainError, build_explain_prompt, explain_job
from app.llm import LLMClient
from app.llm.fake import FakeProvider

GOOD = {
    "summary_urdu": " کلائنٹ کو ایک بکنگ API چاہیے۔ ",
    "summary_roman": "Client ko booking API chahiye.",
    "key_points": ["Budget $1,500", " ", "FastAPI", "a", "b", "c", "d"],
}


def _client(reply: str) -> tuple[LLMClient, FakeProvider]:
    fake = FakeProvider([reply])
    return LLMClient("fake", "m", fake=fake, max_retries=1), fake


def test_prompt_has_title_and_posting():
    prompt = build_explain_prompt("API dev", "Need an API")
    assert "API dev" in prompt and "Need an API" in prompt
    assert "unknown" in build_explain_prompt(None, "t")


def test_parses_trims_and_caps_points():
    client, fake = _client(json.dumps(GOOD))
    out = explain_job("API", "Need an API", client)
    assert out.summary_urdu == "کلائنٹ کو ایک بکنگ API چاہیے۔"
    assert out.summary_roman.startswith("Client ko")
    assert out.key_points == ["Budget $1,500", "FastAPI", "a", "b", "c"]
    assert "Need an API" in fake.calls[0][1]["content"]


def test_missing_summary_is_an_error():
    client, _ = _client(json.dumps({"summary_urdu": "x"}))
    with pytest.raises(ExplainError, match="summary_roman"):
        explain_job(None, "t", client)


def test_non_json_is_an_error():
    client, _ = _client("sorry")
    with pytest.raises(ExplainError):
        explain_job(None, "t", client)
