import json

import pytest

from app.language.explain import EXPLAIN_SYSTEM, explain_job
from app.llm import LLMClient
from app.llm.demo import ANSWERS, demo_reply
from app.parsing.llm import extract_json
from app.prep.generate import PREP_SYSTEM, prepare_interview
from app.proposals.schema import ProposalOptions
from app.proposals.writer import write_proposal


def _client() -> LLMClient:
    from app.llm import FakeProvider

    return LLMClient("fake", "demo", fake=FakeProvider(demo_reply), retry_wait_min=0)


@pytest.mark.parametrize("system", list(ANSWERS))
def test_every_answer_is_json(system):
    reply = demo_reply([{"role": "system", "content": system}, {"role": "user", "content": "x"}])
    assert isinstance(json.loads(reply), dict)


def test_unknown_system_prompt_gets_plain_note():
    reply = demo_reply([{"role": "user", "content": "hello"}])
    assert reply.startswith("Demo mode")


def test_writer_accepts_demo_reply():
    draft = write_proposal("API job", "Need a FastAPI API", [], ProposalOptions(), _client())
    assert draft.hook and draft.proof and draft.plan and draft.question


def test_prep_accepts_demo_reply():
    prep = prepare_interview("API job", "Need a FastAPI API", _client())
    assert prep.likely_questions and prep.clarifying_questions


def test_explain_accepts_demo_reply():
    result = explain_job("API job", "Need a FastAPI API", _client())
    assert result.summary_urdu and result.summary_roman
    assert EXPLAIN_SYSTEM in ANSWERS and PREP_SYSTEM in ANSWERS
    assert extract_json(demo_reply([{"role": "system", "content": PREP_SYSTEM}]))
