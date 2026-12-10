from app.parsing.llm import MAX_PROMPT_CHARS
from app.proposals.schema import ProposalDraft, ProposalOptions

CRITIC_SYSTEM = """You are a strict editor of freelance proposals.
Score the draft against the job. Reply with ONE JSON object and nothing else:
{"specificity": 0-10, "relevance": 0-10, "cliches": 0-10, "length": 0-10, "issues": ["..."]}

- specificity: does it name concrete details of THIS job, with real proof and a real plan?
- relevance: does it answer what the client actually asked for?
- cliches: 10 means no stock phrases ("passionate", "team player", "perfect fit"); 0 is full.
- length: 10 when it fits the word limit and carries enough substance.
- issues: short, actionable fixes, most important first. Empty list if the draft is good."""


def build_critic_prompt(
    title: str | None,
    raw_text: str,
    draft: ProposalDraft,
    options: ProposalOptions,
) -> str:
    body = raw_text[:MAX_PROMPT_CHARS]
    return (
        f"Job title: {title or 'unknown'}\n\nJob posting:\n<<<\n{body}\n>>>\n\n"
        f"Draft proposal (limit {options.length.max_words} words, "
        f"tone {options.tone.value}):\n<<<\n{draft.body}\n>>>"
    )
