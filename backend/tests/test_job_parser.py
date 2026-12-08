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


TEXT = "Hourly: $30-$45\nExpert\nNeed a Django dev for a SaaS dashboard.\nPayment method verified"


def test_parse_job_without_llm_uses_regex_only():
    from app.parsing.parser import parse_job

    outcome = parse_job(TEXT)
    assert not outcome.used_llm and outcome.error is None
    assert outcome.parsed.budget.max == 45
    assert outcome.parsed.skills == ["Django"]


def test_parse_job_with_llm_merges():
    from app.llm import FakeProvider, LLMClient
    from app.parsing.parser import parse_job

    fake = FakeProvider(['{"title": "SaaS dashboard", "skills": ["Chart.js"], "remote": true}'])
    outcome = parse_job(TEXT, LLMClient("fake", "t", fake=fake))
    assert outcome.used_llm
    assert outcome.parsed.title == "SaaS dashboard"
    assert outcome.parsed.skills == ["Django", "Chart.js"]
    assert outcome.parsed.level == "expert"


def test_parse_job_falls_back_when_llm_errors(caplog):
    from app.llm import FakeProvider, LLMClient
    from app.parsing.parser import parse_job

    def down(_messages):
        raise RuntimeError("provider down")

    client = LLMClient("fake", "t", fake=FakeProvider(down), max_retries=1, retry_wait_min=0)
    outcome = parse_job(TEXT, client)
    assert not outcome.used_llm
    assert "provider down" in outcome.error
    assert outcome.parsed.budget.min == 30


def test_parse_job_falls_back_on_garbage_reply():
    from app.llm import FakeProvider, LLMClient
    from app.parsing.parser import parse_job

    outcome = parse_job(TEXT, LLMClient("fake", "t", fake=FakeProvider(["I cannot help"])))
    assert not outcome.used_llm
    assert outcome.error == "no JSON object in LLM reply"
