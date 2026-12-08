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
