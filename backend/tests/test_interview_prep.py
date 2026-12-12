import json

import pytest

from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.prep import PrepError, prepare_interview
from app.prep.generate import MAX_QUESTIONS, build_prep_prompt


def _client(reply: str) -> tuple[LLMClient, FakeProvider]:
    fake = FakeProvider([reply])
    return LLMClient("fake", "m", fake=fake, max_retries=1), fake


def test_prompt_has_title_and_posting():
    prompt = build_prep_prompt("API dev", "Need an API")
    assert "API dev" in prompt and "Need an API" in prompt
    assert "unknown" in build_prep_prompt(None, "t")


def test_parses_dedupes_and_caps():
    reply = json.dumps(
        {
            "likely_questions": ["Have you built this before?", "Have you built this before?", " "]
            + [f"q{i}" for i in range(10)],
            "clarifying_questions": ["What is the deadline?"],
        }
    )
    client, fake = _client(reply)
    prep = prepare_interview("API", "Need an API", client)
    assert prep.likely_questions[0] == "Have you built this before?"
    assert len(prep.likely_questions) == MAX_QUESTIONS
    assert prep.clarifying_questions == ["What is the deadline?"]
    assert "Need an API" in fake.calls[0][1]["content"]


def test_non_list_values_are_ignored():
    client, _ = _client(json.dumps({"likely_questions": "oops", "clarifying_questions": ["Q?"]}))
    prep = prepare_interview(None, "t", client)
    assert prep.likely_questions == []
    assert prep.clarifying_questions == ["Q?"]


def test_empty_reply_is_an_error():
    client, _ = _client(json.dumps({"likely_questions": [], "clarifying_questions": []}))
    with pytest.raises(PrepError, match="no questions"):
        prepare_interview(None, "t", client)


def test_unparseable_reply_is_an_error():
    client, _ = _client("sorry, no")
    with pytest.raises(PrepError):
        prepare_interview(None, "t", client)
