from pydantic import BaseModel

from app.llm import LLMClient
from app.parsing.llm import MAX_PROMPT_CHARS, ParseError, extract_json

EXPLAIN_SYSTEM = """You explain freelance job postings to a Pakistani freelancer who prefers Urdu.
Reply with ONE JSON object and nothing else:
{"summary_urdu": "...", "summary_roman": "...", "key_points": ["..."]}

- summary_urdu: 3-5 short sentences in simple Urdu script: what the client wants, the budget,
  and one thing to watch out for.
- summary_roman: the same summary in Roman Urdu (Latin letters).
- key_points: up to 5 short Roman Urdu bullets (deliverable, budget, skills, deadline, risk).
Keep English technical terms (FastAPI, React, API) as they are. Never invent details."""


class UrduExplanation(BaseModel):
    summary_urdu: str
    summary_roman: str
    key_points: list[str] = []


class ExplainError(Exception):
    """The model reply could not be turned into an Urdu explanation."""


def build_explain_prompt(title: str | None, raw_text: str) -> str:
    return (
        f"Job title: {title or 'unknown'}\n\nJob posting:\n<<<\n{raw_text[:MAX_PROMPT_CHARS]}\n>>>"
    )


def explain_job(title: str | None, raw_text: str, client: LLMClient) -> UrduExplanation:
    """One LLM call -> simple Urdu summary of the job. LLMError passes through."""
    reply = client.complete(build_explain_prompt(title, raw_text), system=EXPLAIN_SYSTEM)
    try:
        data = extract_json(reply.text)
    except ParseError as exc:
        raise ExplainError(str(exc)) from exc
    urdu, roman = data.get("summary_urdu"), data.get("summary_roman")
    if not (isinstance(urdu, str) and urdu.strip() and isinstance(roman, str) and roman.strip()):
        raise ExplainError("explanation needs summary_urdu and summary_roman")
    points = data.get("key_points")
    kept = (
        [str(p).strip() for p in points if str(p).strip()][:5] if isinstance(points, list) else []
    )
    return UrduExplanation(summary_urdu=urdu.strip(), summary_roman=roman.strip(), key_points=kept)
