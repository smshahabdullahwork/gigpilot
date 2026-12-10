import logging

from pydantic import ValidationError

from app.llm import LLMClient, LLMError
from app.parsing.llm import ParseError, extract_json
from app.proposals.critic_prompt import CRITIC_SYSTEM, build_critic_prompt
from app.proposals.critique import CRITERIA, Critique
from app.proposals.rule_critic import rule_critique
from app.proposals.schema import ProposalDraft, ProposalOptions

log = logging.getLogger(__name__)


def llm_critique(
    title: str | None,
    raw_text: str,
    draft: ProposalDraft,
    options: ProposalOptions,
    client: LLMClient,
) -> Critique:
    """One LLM call -> Critique. Raises LLMError or ParseError when there is no usable reply."""
    reply = client.complete(
        build_critic_prompt(title, raw_text, draft, options), system=CRITIC_SYSTEM
    )
    data = extract_json(reply.text)
    issues = data.get("issues")
    try:
        return Critique(
            **{c: _clamp(data.get(c)) for c in CRITERIA},
            issues=[str(i) for i in issues if str(i).strip()] if isinstance(issues, list) else [],
        )
    except (ValidationError, TypeError, ValueError) as exc:
        raise ParseError(f"bad critique: {exc}") from exc


def _clamp(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError("score is not a number")
    return max(0, min(10, round(value)))


def merge(rules: Critique, llm: Critique) -> Critique:
    """Take the harsher score per criterion: the rules catch what the model flatters."""
    scores = {c: min(getattr(rules, c), getattr(llm, c)) for c in CRITERIA}
    issues = list(dict.fromkeys([*rules.issues, *llm.issues]))
    return Critique(**scores, issues=issues)


def critique_draft(
    title: str | None,
    raw_text: str,
    draft: ProposalDraft,
    options: ProposalOptions,
    client: LLMClient | None,
) -> Critique:
    """Rule critique, merged with the LLM critic when a client is given and answers sensibly."""
    rules = rule_critique(draft, title, raw_text, options)
    if client is None:
        return rules
    try:
        return merge(rules, llm_critique(title, raw_text, draft, options, client))
    except (LLMError, ParseError) as exc:
        log.warning("llm critic failed, using rules only: %s", exc)
        return rules
