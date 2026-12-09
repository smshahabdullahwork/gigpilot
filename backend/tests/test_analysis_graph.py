import json

from app.analysis.graph import build_graph
from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.parsing.schema import ParsedJob

POSTING = """Build a FastAPI backend
Fixed price: $1,200
Skills: FastAPI
Proposals: 5 to 10
"""


def test_graph_runs_end_to_end_without_llm():
    out = build_graph().invoke({"raw_text": POSTING, "profile_text": "I ship FastAPI apps"})
    assert out["parsed"].skills == ["FastAPI"]
    assert out["used_llm"] is False
    assert out["analysis"].skill_fit.score == 10


def test_graph_uses_llm_when_given():
    reply = json.dumps({"skills": ["Docker"], "duration": "2 weeks"})
    llm = LLMClient("fake", "m", fake=FakeProvider([reply]), max_retries=1)
    out = build_graph(llm).invoke({"raw_text": POSTING, "profile_text": "FastAPI Docker"})
    assert out["used_llm"] is True
    assert out["parsed"].duration == "2 weeks"
    assert out["analysis"].skill_fit.score == 10


def test_graph_skips_parse_when_already_parsed():
    llm = LLMClient("fake", "m", fake=FakeProvider(["unused"]), max_retries=1)
    parsed = ParsedJob(skills=["Rust"])
    out = build_graph(llm).invoke(
        {"raw_text": POSTING, "profile_text": "FastAPI", "parsed": parsed}
    )
    assert out["parsed"] is parsed
    assert llm.fake.calls == []
    assert out["analysis"].skill_fit.score == 0


def test_graph_survives_llm_failure():
    llm = LLMClient("fake", "m", fake=FakeProvider(["not json"]), max_retries=1)
    out = build_graph(llm).invoke({"raw_text": POSTING})
    assert out["parse_error"]
    assert out["analysis"].overall > 0
