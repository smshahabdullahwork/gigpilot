import json

import pytest

from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.parsing.llm import ParseError
from app.proposals.critic import critique_draft, llm_critique, merge
from app.proposals.critique import Critique
from app.proposals.schema import ProposalDraft, ProposalOptions

DRAFT = ProposalDraft(
    hook="Your FastAPI booking API needs webhooks that survive retries.",
    proof="I built a PostgreSQL shop API that cut duplicate orders by 40%.",
    plan="Audit the webhooks. Add idempotency keys. Load test the booking flow.",
    question="Which provider sends the booking webhooks and how often do they retry?",
)
JOB = "Need a FastAPI developer to harden our booking API webhooks with PostgreSQL."


def _client(reply: str) -> LLMClient:
    return LLMClient("fake", "m", fake=FakeProvider([reply]), max_retries=1)


def _reply(**kw) -> str:
    base = dict(
        specificity=9, relevance=8, cliches=10, length=9, issues=["lead with the retry bug"]
    )
    return json.dumps({**base, **kw})


def test_parses_scores_and_issues():
    c = llm_critique("API", JOB, DRAFT, ProposalOptions(), _client(_reply()))
    assert (c.specificity, c.relevance, c.cliches, c.length) == (9, 8, 10, 9)
    assert c.issues == ["lead with the retry bug"]


def test_scores_are_rounded_and_clamped():
    c = llm_critique(
        "API", JOB, DRAFT, ProposalOptions(), _client(_reply(specificity=12, length=6.6))
    )
    assert (c.specificity, c.length) == (10, 7)


@pytest.mark.parametrize("bad", [{"relevance": "high"}, {"length": None}])
def test_non_numeric_score_is_a_parse_error(bad):
    with pytest.raises(ParseError):
        llm_critique("API", JOB, DRAFT, ProposalOptions(), _client(_reply(**bad)))


def test_merge_takes_the_harsher_score_and_dedupes_issues():
    a = Critique(specificity=9, relevance=3, cliches=10, length=8, issues=["x", "y"])
    b = Critique(specificity=4, relevance=9, cliches=10, length=8, issues=["y", "z"])
    m = merge(a, b)
    assert (m.specificity, m.relevance) == (4, 3)
    assert m.issues == ["x", "y", "z"]


def test_critique_without_client_is_rules_only():
    assert critique_draft("API", JOB, DRAFT, ProposalOptions(), None).overall >= 8


def test_critique_merges_llm_scores():
    c = critique_draft("API", JOB, DRAFT, ProposalOptions(), _client(_reply(relevance=2)))
    assert c.relevance == 2
    assert "lead with the retry bug" in c.issues


def test_llm_failure_falls_back_to_rules():
    c = critique_draft("API", JOB, DRAFT, ProposalOptions(), _client("not json"))
    assert c.issues == []
    assert c.overall >= 8
