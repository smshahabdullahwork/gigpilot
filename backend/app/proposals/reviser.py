from app.llm import LLMClient
from app.parsing.llm import MAX_PROMPT_CHARS, ParseError, extract_json
from app.proposals.critique import Critique
from app.proposals.schema import ProposalDraft, ProposalOptions
from app.proposals.writer import PARTS, ProposalError

REVISER_SYSTEM = """You revise a freelance proposal using an editor's notes.
Keep what already works. Fix every issue listed. Do not invent clients, numbers or results.
Reply with ONE JSON object and nothing else:
{"hook": "...", "proof": "...", "plan": "...", "question": "..."}"""


def build_reviser_prompt(
    title: str | None,
    raw_text: str,
    draft: ProposalDraft,
    critique: Critique,
    options: ProposalOptions,
) -> str:
    issues = (
        "\n".join(f"- {i}" for i in critique.issues) or f"- raise the {critique.weakest()} score"
    )
    body = raw_text[:MAX_PROMPT_CHARS]
    return (
        f"Job title: {title or 'unknown'}\n\nJob posting:\n<<<\n{body}\n>>>\n\n"
        f"Current draft:\n{draft.model_dump_json(indent=2)}\n\n"
        f"Scores (0-10): specificity {critique.specificity}, relevance {critique.relevance}, "
        f"cliches {critique.cliches}, length {critique.length}.\n"
        f"Fix these issues:\n{issues}\n\n"
        f"Tone: {options.tone.value}. Keep the whole proposal under "
        f"{options.length.max_words} words."
    )


def revise_proposal(
    title: str | None,
    raw_text: str,
    draft: ProposalDraft,
    critique: Critique,
    options: ProposalOptions,
    client: LLMClient,
) -> ProposalDraft:
    """One LLM call -> improved ProposalDraft. LLMError passes through."""
    prompt = build_reviser_prompt(title, raw_text, draft, critique, options)
    reply = client.complete(prompt, system=REVISER_SYSTEM)
    try:
        data = extract_json(reply.text)
    except ParseError as exc:
        raise ProposalError(str(exc)) from exc
    missing = [p for p in PARTS if not isinstance(data.get(p), str) or not data[p].strip()]
    if missing:
        raise ProposalError(f"revision is missing: {', '.join(missing)}")
    return ProposalDraft(**{p: data[p].strip() for p in PARTS})
