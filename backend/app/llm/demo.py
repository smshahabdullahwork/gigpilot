"""Canned LLM answers for demo mode: every feature works with no API key or network."""

import json

from app.language.explain import EXPLAIN_SYSTEM
from app.parsing.llm import SYSTEM_PROMPT as PARSE_SYSTEM
from app.prep.generate import PREP_SYSTEM
from app.proposals.critic_prompt import CRITIC_SYSTEM
from app.proposals.prompt import SYSTEM_PROMPT as WRITER_SYSTEM
from app.proposals.reviser import REVISER_SYSTEM
from app.redflags.llm import SYSTEM_PROMPT as REDFLAG_SYSTEM

PROPOSAL = {
    "hook": (
        "Your post asks for someone who can ship a working first version quickly, "
        "and that is how I like to start."
    ),
    "proof": (
        "In a recent project I built and deployed a similar API end to end, "
        "with tests and a short handover note."
    ),
    "plan": (
        "Day one: confirm scope and access. Then a thin working slice, "
        "a review with you, and the rest in small tested steps."
    ),
    "question": "Which part of this matters most to you in the first week?",
}

ANSWERS: dict[str, dict] = {
    PARSE_SYSTEM: {},
    REDFLAG_SYSTEM: {"flags": []},
    WRITER_SYSTEM: PROPOSAL,
    REVISER_SYSTEM: PROPOSAL,
    CRITIC_SYSTEM: {
        "specificity": 8,
        "relevance": 8,
        "cliches": 9,
        "length": 9,
        "issues": [],
    },
    PREP_SYSTEM: {
        "likely_questions": [
            "Have you built something like this before?",
            "How soon can you start, and how long will it take?",
        ],
        "clarifying_questions": [
            "What does done look like for the first milestone?",
            "Who signs off on the work?",
        ],
    },
    EXPLAIN_SYSTEM: {
        "summary_urdu": "کلائنٹ کو ایک کام کرنے والا پہلا ورژن چاہیے۔ بجٹ پوسٹ میں دیکھ لیں۔",
        "summary_roman": (
            "Client ko ek kaam karne wala pehla version chahiye. Budget post mein dekh lein."
        ),
        "key_points": ["Deliverable: pehla working version", "Budget post mein check karein"],
    },
}


def demo_reply(messages: list[dict]) -> str:
    """JSON answer matching the task named in the system prompt, or a plain note if unknown."""
    system = next((m["content"] for m in messages if m["role"] == "system"), "")
    answer = ANSWERS.get(system)
    if answer is None:
        return "Demo mode: no canned answer for this request."
    return json.dumps(answer, ensure_ascii=False)
