"""Ask the LLM for the fields regex cannot read, and turn its reply into a ParsedJob."""

import json
import re

_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


class ParseError(Exception):
    """The LLM reply could not be turned into a ParsedJob."""


def extract_json(reply: str) -> dict:
    """Pull the JSON object out of an LLM reply.

    Models wrap JSON in code fences or add a sentence before it even when told not to,
    so look inside fences first, then fall back to the outermost ``{...}``.
    """
    fenced = _FENCE.search(reply)
    candidate = fenced.group(1) if fenced else reply
    start, end = candidate.find("{"), candidate.rfind("}")
    if start == -1 or end <= start:
        raise ParseError("no JSON object in LLM reply")
    try:
        data = json.loads(candidate[start : end + 1])
    except json.JSONDecodeError as exc:
        raise ParseError(f"invalid JSON from LLM: {exc.msg}") from exc
    if not isinstance(data, dict):
        raise ParseError("LLM reply is not a JSON object")
    return data
