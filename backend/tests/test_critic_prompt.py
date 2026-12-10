from app.proposals.critic_prompt import CRITIC_SYSTEM, build_critic_prompt
from app.proposals.schema import Length, ProposalDraft, ProposalOptions

DRAFT = ProposalDraft(hook="H1", proof="P1", plan="L1", question="Q1?")


def test_prompt_has_job_draft_and_limits():
    prompt = build_critic_prompt(
        "API dev", "Need an API", DRAFT, ProposalOptions(length=Length.LONG)
    )
    assert "API dev" in prompt and "Need an API" in prompt
    assert "H1\n\nP1\n\nL1\n\nQ1?" in prompt
    assert "limit 230 words" in prompt


def test_unknown_title_is_labelled():
    assert "unknown" in build_critic_prompt(None, "t", DRAFT, ProposalOptions())


def test_system_prompt_names_every_score():
    for key in ("specificity", "relevance", "cliches", "length", "issues"):
        assert key in CRITIC_SYSTEM
