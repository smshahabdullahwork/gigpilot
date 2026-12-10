from app.language import Language, detect_language
from app.parsing.llm import MAX_PROMPT_CHARS
from app.proposals.projects import RelevantProject
from app.proposals.schema import ProposalOptions

SYSTEM_PROMPT = """You write freelance proposals that get replies.
Reply with ONE JSON object and nothing else:
{"hook": "...", "proof": "...", "plan": "...", "question": "..."}

- hook: 1-2 sentences that show you read THIS job. Name a concrete detail from it.
- proof: tie 2-3 of the freelancer's real projects (given below) to what the client needs.
  Only use facts from the projects provided. Never invent clients, numbers or results.
- plan: the first steps you would take, specific to the job.
- question: ONE sharp clarifying question about scope, data or constraints.
No greetings like "Dear Sir", no "I am writing to apply", no filler praise."""


def _brief_section(brief: str | None) -> str:
    """The freelancer's own notes. Urdu and Roman Urdu are understood, the proposal is English."""
    if not brief or not brief.strip():
        return ""
    language = detect_language(brief)
    note = {
        Language.URDU: "written in Urdu",
        Language.ROMAN_URDU: "written in Roman Urdu (Urdu in Latin letters)",
        Language.ENGLISH: "written in English",
    }[language]
    return (
        f"Freelancer's own notes on how to pitch ({note}). Follow them, but write the whole "
        f"proposal in natural English and do not quote the notes:\n<<<\n{brief.strip()}\n>>>\n\n"
    )


def build_prompt(
    title: str | None,
    raw_text: str,
    projects: list[RelevantProject],
    options: ProposalOptions,
) -> str:
    body = raw_text if len(raw_text) <= MAX_PROMPT_CHARS else raw_text[:MAX_PROMPT_CHARS]
    if projects:
        shown = "\n\n".join(f"[{p.title}] ({p.kind})\n{p.excerpt}" for p in projects)
    else:
        shown = "(no portfolio uploaded: keep proof general and do not invent projects)"
    return (
        f"Job title: {title or 'unknown'}\n\nJob posting:\n<<<\n{body}\n>>>\n\n"
        f"Freelancer's relevant projects:\n{shown}\n\n"
        f"{_brief_section(options.brief)}"
        f"Tone: {options.tone.value}. Keep the whole proposal under "
        f"{options.length.max_words} words."
    )
