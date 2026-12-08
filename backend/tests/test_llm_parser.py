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
