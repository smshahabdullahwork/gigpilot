from app.proposals.projects import RelevantProject
from app.proposals.prompt import SYSTEM_PROMPT, build_prompt
from app.proposals.schema import Length, ProposalOptions, Tone

PROJECT = RelevantProject(1, "Shop API", "project", "FastAPI backend for a shop", 0.8)


def test_prompt_contains_job_projects_and_limits():
    prompt = build_prompt(
        "API dev",
        "Need a FastAPI API",
        [PROJECT],
        ProposalOptions(tone=Tone.FRIENDLY, length=Length.SHORT),
    )
    assert "API dev" in prompt and "Need a FastAPI API" in prompt
    assert "[Shop API] (project)" in prompt
    assert "friendly" in prompt
    assert "under 90 words" in prompt


def test_prompt_without_projects_warns_against_inventing():
    prompt = build_prompt(None, "text", [], ProposalOptions())
    assert "do not invent projects" in prompt
    assert "unknown" in prompt


def test_long_posting_is_truncated():
    prompt = build_prompt("t", "x" * 50_000, [], ProposalOptions())
    assert len(prompt) < 14_000


def test_system_prompt_names_all_four_parts():
    for part in ("hook", "proof", "plan", "question"):
        assert part in SYSTEM_PROMPT
