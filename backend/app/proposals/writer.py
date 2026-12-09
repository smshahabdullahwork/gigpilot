from app.llm import LLMClient
from app.parsing.llm import ParseError, extract_json
from app.proposals.projects import RelevantProject
from app.proposals.prompt import SYSTEM_PROMPT, build_prompt
from app.proposals.schema import ProposalDraft, ProposalOptions

PARTS = ("hook", "proof", "plan", "question")


class ProposalError(Exception):
    """The model reply could not be turned into a four-part proposal."""


def write_proposal(
    title: str | None,
    raw_text: str,
    projects: list[RelevantProject],
    options: ProposalOptions,
    client: LLMClient,
) -> ProposalDraft:
    """One LLM call -> ProposalDraft. LLMError from the client passes through."""
    reply = client.complete(build_prompt(title, raw_text, projects, options), system=SYSTEM_PROMPT)
    try:
        data = extract_json(reply.text)
    except ParseError as exc:
        raise ProposalError(str(exc)) from exc
    missing = [p for p in PARTS if not isinstance(data.get(p), str) or not data[p].strip()]
    if missing:
        raise ProposalError(f"proposal is missing: {', '.join(missing)}")
    return ProposalDraft(**{p: data[p].strip() for p in PARTS})
