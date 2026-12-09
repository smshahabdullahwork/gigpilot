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
    # only the red-flag pass may call the model, never the parser
    systems = [m[0]["content"] for m in llm.fake.calls]
    assert not any("extract structured data" in s for s in systems)
    assert out["analysis"].skill_fit.score == 0


def test_graph_reports_red_flags():
    out = build_graph().invoke({"raw_text": POSTING + "Message me on Telegram to start."})
    assert [f.code for f in out["red_flags"].flags] == ["messaging_app_contact"]


def test_graph_clean_posting_has_no_red_flags():
    assert build_graph().invoke({"raw_text": POSTING})["red_flags"].flags == []


def test_graph_survives_llm_failure():
    llm = LLMClient("fake", "m", fake=FakeProvider(["not json"]), max_retries=1)
    out = build_graph(llm).invoke({"raw_text": POSTING})
    assert out["parse_error"]
    assert out["analysis"].overall > 0
