import logging
from dataclasses import dataclass, field

from app.llm import LLMClient, LLMError
from app.proposals.critic import critique_draft
from app.proposals.critique import Critique
from app.proposals.reviser import revise_proposal
from app.proposals.schema import ProposalDraft, ProposalOptions
from app.proposals.writer import ProposalError

log = logging.getLogger(__name__)

MAX_LOOPS = 2  # hard ceiling on revisions, whatever the caller asks for
PASS_SCORE = 8.0


@dataclass
class Refinement:
    draft: ProposalDraft
    critique: Critique  # of the returned draft
    first_critique: Critique  # of the draft as first written
    revisions: int = 0  # revisions that were kept
    history: list[float] = field(default_factory=list)  # overall score after each critique


def refine(
    title: str | None,
    raw_text: str,
    draft: ProposalDraft,
    options: ProposalOptions,
    client: LLMClient | None,
    max_loops: int = MAX_LOOPS,
    pass_score: float = PASS_SCORE,
) -> Refinement:
    """Critique the draft and revise it until it passes or the loops run out (max 2).

    A revision that does not beat the current draft is dropped and ends the loop, so a bad
    rewrite can never replace a better draft. Critic/reviser failures keep the current draft.
    """
    first = critique_draft(title, raw_text, draft, options, client)
    result = Refinement(draft=draft, critique=first, first_critique=first, history=[first.overall])
    if client is None:
        return result
    for _ in range(min(max_loops, MAX_LOOPS)):
        if result.critique.overall >= pass_score:
            break
        try:
            revised = revise_proposal(
                title, raw_text, result.draft, result.critique, options, client
            )
        except (LLMError, ProposalError) as exc:
            log.warning("revision failed, keeping current draft: %s", exc)
            break
        scored = critique_draft(title, raw_text, revised, options, client)
        result.history.append(scored.overall)
        if scored.overall <= result.critique.overall:
            break
        result.draft, result.critique = revised, scored
        result.revisions += 1
    return result
