from app.llm import LLMClient
from app.parsing.llm import MAX_PROMPT_CHARS, ParseError, extract_json
from app.prep.schema import InterviewPrep

MAX_QUESTIONS = 6

PREP_SYSTEM = """You prepare a freelancer for a client chat about a job posting.
Reply with ONE JSON object and nothing else:
{"likely_questions": ["..."], "clarifying_questions": ["..."]}

- likely_questions: what this client will probably ask the freelancer (experience, process,
  timeline, price). Specific to the posting, not generic.
- clarifying_questions: what the freelancer should ask the client to remove ambiguity (scope,
  budget, deadline, access, who decides). Only questions the posting leaves unanswered.
Short, plain English, at most 6 each. Never invent details."""


class PrepError(Exception):
    """The model reply could not be turned into interview prep."""


def build_prep_prompt(title: str | None, raw_text: str) -> str:
    return (
        f"Job title: {title or 'unknown'}\n\nJob posting:\n<<<\n{raw_text[:MAX_PROMPT_CHARS]}\n>>>"
    )


def _clean(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    seen = dict.fromkeys(str(q).strip() for q in value if str(q).strip())
    return list(seen)[:MAX_QUESTIONS]


def prepare_interview(title: str | None, raw_text: str, client: LLMClient) -> InterviewPrep:
    """One LLM call -> likely client questions and clarifying questions. LLMError passes through."""
    reply = client.complete(build_prep_prompt(title, raw_text), system=PREP_SYSTEM)
    try:
        data = extract_json(reply.text)
    except ParseError as exc:
        raise PrepError(str(exc)) from exc
    prep = InterviewPrep(
        likely_questions=_clean(data.get("likely_questions")),
        clarifying_questions=_clean(data.get("clarifying_questions")),
    )
    if not (prep.likely_questions or prep.clarifying_questions):
        raise PrepError("reply has no questions")
    return prep
