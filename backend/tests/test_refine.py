import json

from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.proposals.refine import MAX_LOOPS, refine
from app.proposals.schema import ProposalDraft, ProposalOptions

JOB = "Need a FastAPI developer to harden our booking API webhooks with PostgreSQL."
WEAK = ProposalDraft(hook="Dear Sir, hello", proof="I am good", plan="I will do it", question="Ok?")
STRONG = {
    "hook": "Your FastAPI booking API needs webhooks that survive retries.",
    "proof": "I built a PostgreSQL shop API that cut duplicate orders by 40%.",
    "plan": "Audit the webhooks. Add idempotency keys. Load test the booking flow.",
    "question": "Which provider sends the booking webhooks and how often do they retry?",
}
MID = {**STRONG, "hook": "Hello there", "question": "Ok?"}
GOOD_SCORES = json.dumps(dict(specificity=9, relevance=9, cliches=10, length=9, issues=[]))
BAD_SCORES = json.dumps(
    dict(specificity=2, relevance=2, cliches=10, length=9, issues=["be specific"])
)


def _llm(revisions: list[dict], scores: str = GOOD_SCORES) -> tuple[LLMClient, dict]:
    seen = {"critic": 0, "reviser": 0}

    def respond(messages: list[dict]) -> str:
        if "strict editor" in messages[0]["content"]:
            seen["critic"] += 1
            return scores
        seen["reviser"] += 1
        return json.dumps(revisions[min(seen["reviser"], len(revisions)) - 1])

    return LLMClient("fake", "m", fake=FakeProvider(respond), max_retries=1), seen


def test_good_draft_is_left_alone():
    good = ProposalDraft(**STRONG)
    client, seen = _llm([MID])
    out = refine("API", JOB, good, ProposalOptions(), client)
    assert out.draft == good and out.revisions == 0
    assert seen["reviser"] == 0


def test_weak_draft_is_revised_once_then_passes():
    client, seen = _llm([STRONG])
    out = refine("API", JOB, WEAK, ProposalOptions(), client)
    assert out.revisions == 1 and seen["reviser"] == 1
    assert out.draft.hook == STRONG["hook"]
    assert out.critique.overall > out.first_critique.overall
    assert len(out.history) == 2


def test_never_more_than_two_loops_even_if_asked():
    calls = {"critic": 0, "reviser": 0}

    def respond(messages: list[dict]) -> str:
        if "strict editor" in messages[0]["content"]:
            calls["critic"] += 1
            level = 2 + calls["critic"]  # each critique is a bit kinder, but never passes
            return json.dumps(
                dict(specificity=level, relevance=level, cliches=10, length=10, issues=["more"])
            )
        calls["reviser"] += 1
        return json.dumps(STRONG)

    client = LLMClient("fake", "m", fake=FakeProvider(respond), max_retries=1)
    out = refine("API", JOB, WEAK, ProposalOptions(), client, max_loops=5)
    assert calls["reviser"] == MAX_LOOPS == out.revisions
    assert len(out.history) == MAX_LOOPS + 1


def test_worse_revision_is_dropped():
    client, _ = _llm(
        [{"hook": "Dear Sir", "proof": "I am a team player", "plan": "ok", "question": "?"}]
    )
    out = refine("API", JOB, WEAK, ProposalOptions(), client)
    assert out.draft == WEAK and out.revisions == 0


def test_reviser_failure_keeps_the_draft():
    def respond(messages: list[dict]) -> str:
        return GOOD_SCORES if "strict editor" in messages[0]["content"] else "not json"

    client = LLMClient("fake", "m", fake=FakeProvider(respond), max_retries=1)
    out = refine("API", JOB, WEAK, ProposalOptions(), client, pass_score=9.9)
    assert out.draft == WEAK and out.revisions == 0


def test_no_client_means_critique_only():
    out = refine("API", JOB, WEAK, ProposalOptions(), None)
    assert out.draft == WEAK and out.revisions == 0
    assert out.critique == out.first_critique
