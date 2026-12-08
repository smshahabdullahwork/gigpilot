import pytest

from app.parsing.llm import ParseError, extract_json


@pytest.mark.parametrize(
    "reply",
    [
        '{"title": "API"}',
        '```json\n{"title": "API"}\n```',
        '```\n{"title": "API"}\n```',
        'Sure! Here is the data:\n{"title": "API"}\nLet me know if you need more.',
    ],
)
def test_extract_json_handles_common_wrappers(reply):
    assert extract_json(reply) == {"title": "API"}


@pytest.mark.parametrize(
    "reply",
    ["no json here", '{"title": "API"', "```json\n[1, 2]\n```", "{not: valid}"],
)
def test_extract_json_rejects_bad_replies(reply):
    with pytest.raises(ParseError):
        extract_json(reply)


def test_build_prompt_includes_text_and_hints():
    from app.parsing.llm import build_prompt
    from app.parsing.schema import Budget, ParsedJob

    hints = ParsedJob(budget=Budget(type="hourly", min=25, max=40), skills=["Python"])
    prompt = build_prompt("Need a Python dev", hints)
    assert "Need a Python dev" in prompt
    assert '"skills": ["Python"]' in prompt
    assert '"type": "hourly"' in prompt


def test_build_prompt_skips_empty_hints_and_truncates_long_text():
    from app.parsing.llm import MAX_PROMPT_CHARS, build_prompt
    from app.parsing.schema import ParsedJob

    prompt = build_prompt("x" * (MAX_PROMPT_CHARS + 50), ParsedJob())
    assert "[truncated]" in prompt
    assert "already read" not in prompt
    assert len(prompt) < MAX_PROMPT_CHARS + 100


def _client(reply):
    from app.llm import FakeProvider, LLMClient

    return LLMClient("fake", "test", fake=FakeProvider([reply]))


def test_llm_extract_validates_and_normalises():
    from app.parsing.llm import llm_extract

    reply = """```json
    {"title": "Booking API", "budget": {"type": "fixed", "min": 800, "max": 800},
     "skills": ["postgres", "FastAPI", "PostgreSQL", " ", 5], "level": "expert",
     "client": {"payment_verified": true, "rating": "4.8", "country": null},
     "remote": true, "confidence": 0.9}
    ```"""
    parsed = llm_extract("job text", _client(reply))
    assert parsed.title == "Booking API"
    assert parsed.budget.min == 800
    assert parsed.skills == ["PostgreSQL", "FastAPI"]
    assert parsed.client.rating == 4.8 and parsed.client.country is None
    assert parsed.remote is True


def test_llm_extract_drops_budget_without_type_and_bad_shapes():
    from app.parsing.llm import llm_extract

    reply = '{"budget": {"min": 10}, "client": "unknown", "skills": "python"}'
    parsed = llm_extract("job text", _client(reply))
    assert parsed.budget is None
    assert parsed.skills == []


def test_llm_extract_sends_system_prompt_and_hints():
    from app.llm import FakeProvider, LLMClient
    from app.parsing.llm import SYSTEM_PROMPT, llm_extract
    from app.parsing.schema import ParsedJob

    fake = FakeProvider(["{}"])
    llm_extract("job text", LLMClient("fake", "t", fake=fake), ParsedJob(connects=8))
    system, user = fake.calls[0]
    assert system == {"role": "system", "content": SYSTEM_PROMPT}
    assert '"connects": 8' in user["content"]


def test_llm_extract_raises_on_schema_mismatch():
    from app.parsing.llm import llm_extract

    with pytest.raises(ParseError):
        llm_extract("job text", _client('{"level": "wizard"}'))
