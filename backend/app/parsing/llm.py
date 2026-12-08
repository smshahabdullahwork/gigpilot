"""Ask the LLM for the fields regex cannot read, and turn its reply into a ParsedJob."""

import json
import re

from pydantic import ValidationError

from app.llm import LLMClient
from app.parsing.schema import ParsedJob
from app.parsing.skills import canonical_skill

MAX_PROMPT_CHARS = 12_000

SYSTEM_PROMPT = """You extract structured data from freelance job postings.
Reply with ONE JSON object and nothing else. Use null when the posting does not say.
Never guess numbers: only copy amounts, counts and ratings that appear in the text.

Fields:
- title: short job title
- budget: {"type": "fixed" | "hourly", "min": number, "max": number, "currency": "USD"} or null
- skills: list of concrete technologies or skills the client asks for
- duration: how long the work lasts, e.g. "1 to 3 months", "2 weeks"
- level: "entry" | "intermediate" | "expert"
- client: {"payment_verified": bool, "rating": number 0-5, "reviews": int,
           "total_spent": number, "hires": int, "country": string}
- proposals: competition as shown, e.g. "10 to 15"
- connects: int, Upwork connects needed to apply
- remote: true if the job can be done remotely, false if on-site only"""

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


def build_prompt(text: str, hints: ParsedJob | None = None) -> str:
    """User prompt for one posting. Regex findings are passed so the model can trust them."""
    body = text if len(text) <= MAX_PROMPT_CHARS else text[:MAX_PROMPT_CHARS] + "\n[truncated]"
    parts = [f"Job posting:\n<<<\n{body}\n>>>"]
    if hints is not None:
        known = hints.model_dump(mode="json", exclude_none=True, exclude_defaults=True)
        if known:
            parts.append(
                "These fields were already read exactly from the page; keep them as they are:\n"
                + json.dumps(known, sort_keys=True)
            )
    return "\n\n".join(parts)


def _clean(data: dict) -> dict:
    """Drop what the model made up outside the schema and normalise skill names."""
    allowed = set(ParsedJob.model_fields)
    cleaned = {k: v for k, v in data.items() if k in allowed and v is not None}
    budget = cleaned.get("budget")
    if not isinstance(budget, dict) or budget.get("type") not in ("fixed", "hourly"):
        cleaned.pop("budget", None)
    if isinstance(cleaned.get("client"), dict):
        cleaned["client"] = {k: v for k, v in cleaned["client"].items() if v is not None}
    else:
        cleaned.pop("client", None)
    skills = cleaned.get("skills")
    if isinstance(skills, list):
        seen: dict[str, None] = {}
        for s in skills:
            if isinstance(s, str) and s.strip():
                seen.setdefault(canonical_skill(s), None)
        cleaned["skills"] = list(seen)
    else:
        cleaned.pop("skills", None)
    return cleaned


def llm_extract(text: str, client: LLMClient, hints: ParsedJob | None = None) -> ParsedJob:
    """One LLM call -> validated ParsedJob. Raises ParseError if the reply is unusable."""
    reply = client.complete(build_prompt(text, hints), system=SYSTEM_PROMPT)
    data = _clean(extract_json(reply.text))
    try:
        return ParsedJob.model_validate(data)
    except ValidationError as exc:
        raise ParseError(f"LLM reply did not match the schema: {exc.error_count()} errors") from exc
