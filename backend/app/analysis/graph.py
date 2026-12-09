"""LangGraph pipeline: ingest -> parse -> score."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.analysis.rubric import score_job
from app.analysis.schema import JobAnalysis
from app.llm import LLMClient
from app.parsing.parser import parse_job
from app.parsing.schema import ParsedJob
from app.redflags.detector import detect_red_flags
from app.redflags.schema import RedFlagReport


class AnalysisState(TypedDict, total=False):
    raw_text: str
    profile_text: str
    parsed: ParsedJob | None  # set up front when the job was already parsed
    used_llm: bool
    parse_error: str | None
    red_flags: RedFlagReport
    analysis: JobAnalysis


def ingest_node(state: AnalysisState) -> AnalysisState:
    """Normalise the inputs so later nodes can rely on them."""
    return {
        "raw_text": state.get("raw_text", "").strip(),
        "profile_text": state.get("profile_text", ""),
    }


def make_parse_node(llm: LLMClient | None):
    def parse_node(state: AnalysisState) -> AnalysisState:
        if state.get("parsed") is not None:
            return {}
        outcome = parse_job(state["raw_text"], llm)
        return {
            "parsed": outcome.parsed,
            "used_llm": outcome.used_llm,
            "parse_error": outcome.error,
        }

    return parse_node


def make_redflag_node(llm: LLMClient | None):
    def redflag_node(state: AnalysisState) -> AnalysisState:
        return {"red_flags": detect_red_flags(state["raw_text"], llm)}

    return redflag_node


def score_node(state: AnalysisState) -> AnalysisState:
    parsed = state.get("parsed") or ParsedJob()
    return {"analysis": score_job(parsed, state.get("profile_text", ""))}


def build_graph(llm: LLMClient | None = None):
    graph = StateGraph(AnalysisState)
    graph.add_node("ingest", ingest_node)
    graph.add_node("parse", make_parse_node(llm))
    graph.add_node("redflags", make_redflag_node(llm))
    graph.add_node("score", score_node)
    graph.add_edge(START, "ingest")
    graph.add_edge("ingest", "parse")
    graph.add_edge("parse", "redflags")
    graph.add_edge("redflags", "score")
    graph.add_edge("score", END)
    return graph.compile()
