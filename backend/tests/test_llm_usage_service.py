from sqlmodel import select

from app.llm.client import LLMResponse
from app.llm.usage import Usage
from app.models import LLMCall
from app.services.llm_usage import record_call


def test_fresh_call_is_logged_with_its_usage(engine, db):
    record_call(engine, LLMResponse("t", "fake/m", usage=Usage(10, 4, 0.002)))
    row = db.exec(select(LLMCall)).one()
    assert (row.model, row.prompt_tokens, row.completion_tokens) == ("fake/m", 10, 4)
    assert row.cost_usd == 0.002 and row.cached is False


def test_cached_call_is_logged_as_free(engine, db):
    record_call(engine, LLMResponse("t", "fake/m", cached=True))
    row = db.exec(select(LLMCall)).one()
    assert row.cached is True and row.cost_usd == 0 and row.prompt_tokens == 0
