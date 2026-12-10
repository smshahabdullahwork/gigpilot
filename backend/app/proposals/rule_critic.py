from app.proposals.checks import (
    cliche_score,
    find_cliches,
    job_terms,
    length_score,
    relevance_score,
    specificity_score,
    word_count,
)
from app.proposals.critique import Critique
from app.proposals.schema import ProposalDraft, ProposalOptions


def rule_critique(
    draft: ProposalDraft,
    title: str | None,
    raw_text: str,
    options: ProposalOptions,
) -> Critique:
    """Free, offline critique: counts and keyword checks, no LLM call."""
    terms = job_terms(title, raw_text)
    body = draft.body
    cliches = find_cliches(body)
    limit = options.length.max_words
    scores = dict(
        specificity=specificity_score(draft, terms),
        relevance=relevance_score(body, terms),
        cliches=cliche_score(body),
        length=length_score(body, limit),
    )
    issues = []
    if scores["specificity"] < 7:
        issues.append("name concrete details from the job in the hook, proof and plan")
    if scores["relevance"] < 7:
        issues.append(f"mention the job's own terms: {', '.join(terms[:5])}")
    if cliches:
        issues.append(f"remove stock phrases: {', '.join(cliches)}")
    words = word_count(body)
    if words > limit:
        issues.append(f"cut {words - limit} words to stay under {limit}")
    elif scores["length"] < 7:
        issues.append("add substance: the draft is too thin")
    return Critique(**scores, issues=issues)
