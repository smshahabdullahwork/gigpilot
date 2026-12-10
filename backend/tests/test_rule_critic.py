from app.proposals.rule_critic import rule_critique
from app.proposals.schema import Length, ProposalDraft, ProposalOptions

JOB = "Need a FastAPI developer to harden our booking API webhooks with PostgreSQL."

GOOD = ProposalDraft(
    hook="Your FastAPI booking API needs webhooks that survive retries.",
    proof="I built a PostgreSQL shop API that cut duplicate orders by 40%.",
    plan="Audit the webhooks. Add idempotency keys. Load test the booking flow.",
    question="Which provider sends the booking webhooks and how often do they retry?",
)

BAD = ProposalDraft(
    hook="Dear Sir, I am writing to apply.",
    proof="I am a hardworking team player.",
    plan="I will do it.",
    question="Ok?",
)


def test_good_draft_has_no_issues():
    c = rule_critique(GOOD, "API", JOB, ProposalOptions())
    assert c.issues == []
    assert c.overall >= 8


def test_bad_draft_gets_actionable_issues():
    c = rule_critique(BAD, "API", JOB, ProposalOptions())
    assert c.cliches == 0
    assert c.overall < 4
    text = " ".join(c.issues)
    assert "stock phrases" in text and "dear sir" in text
    assert "job's own terms" in text
    assert "too thin" in text


def test_over_length_issue_says_how_much_to_cut():
    long = GOOD.model_copy(update={"plan": " ".join(["step"] * 120)})
    c = rule_critique(long, "API", JOB, ProposalOptions(length=Length.SHORT))
    assert any(i.startswith("cut ") and "under 90" in i for i in c.issues)
    assert c.length < 5
