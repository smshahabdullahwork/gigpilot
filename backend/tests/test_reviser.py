import json

import pytest

from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.proposals.critique import Critique
from app.proposals.reviser import build_reviser_prompt, revise_proposal
from app.proposals.schema import Length, ProposalDraft, ProposalOptions
from app.proposals.writer import ProposalError

DRAFT = ProposalDraft(hook="H", proof="P", plan="L", question="Q?")
CRIT = Critique(specificity=3, relevance=8, cliches=7, length=9, issues=["name the webhook bug"])
BETTER = {"hook": " New hook ", "proof": "P2", "plan": "L2", "question": "Q2?"}


def _client(reply: str) -> tuple[LLMClient, FakeProvider]:
    fake = FakeProvider([reply])
    return LLMClient("fake", "m", fake=fake, max_retries=1), fake


def test_prompt_carries_draft_scores_issues_and_limits():
    opts = ProposalOptions(length=Length.SHORT)
    prompt = build_reviser_prompt("API", "Need an API", DRAFT, CRIT, opts)
    assert "Need an API" in prompt and '"hook": "H"' in prompt
    assert "specificity 3" in prompt
    assert "- name the webhook bug" in prompt
    assert "under 90 words" in prompt


def test_prompt_without_issues_targets_the_weakest_score():
    prompt = build_reviser_prompt(
        None, "t", DRAFT, CRIT.model_copy(update={"issues": []}), ProposalOptions()
    )
    assert "raise the specificity score" in prompt


def test_returns_trimmed_revision():
    client, fake = _client(json.dumps(BETTER))
    out = revise_proposal("API", "Need an API", DRAFT, CRIT, ProposalOptions(), client)
    assert out.hook == "New hook" and out.question == "Q2?"
    assert "name the webhook bug" in fake.calls[0][1]["content"]


def test_missing_part_is_an_error():
    client, _ = _client(json.dumps({"hook": "h"}))
    with pytest.raises(ProposalError, match="revision is missing: proof, plan, question"):
        revise_proposal(None, "t", DRAFT, CRIT, ProposalOptions(), client)


def test_non_json_is_an_error():
    client, _ = _client("sorry")
    with pytest.raises(ProposalError):
        revise_proposal(None, "t", DRAFT, CRIT, ProposalOptions(), client)
