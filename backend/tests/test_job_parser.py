from app.parsing.parser import merge
from app.parsing.schema import Budget, ClientStats, ParsedJob


def test_merge_prefers_regex_values_and_fills_gaps_from_llm():
    exact = ParsedJob(
        budget=Budget(type="hourly", min=25, max=40),
        skills=["Python", "FastAPI"],
        client=ClientStats(payment_verified=True, total_spent=20_000),
        connects=16,
    )
    llm = ParsedJob(
        title="Booking API",
        budget=Budget(type="fixed", min=999, max=999),
        skills=["FastAPI", "Stripe"],
        level="expert",
        client=ClientStats(payment_verified=False, country="Canada"),
        remote=True,
    )
    merged = merge(exact, llm)
    assert merged.budget.type == "hourly"
    assert merged.title == "Booking API"
    assert merged.level == "expert"
    assert merged.remote is True
    assert merged.connects == 16
    assert merged.skills == ["Python", "FastAPI", "Stripe"]
    assert merged.client.payment_verified is True
    assert merged.client.country == "Canada"
    assert merged.client.total_spent == 20_000


def test_merge_does_not_mutate_inputs():
    exact = ParsedJob(skills=["Python"])
    llm = ParsedJob(skills=["Go"])
    merge(exact, llm)
    assert exact.skills == ["Python"] and llm.skills == ["Go"]
