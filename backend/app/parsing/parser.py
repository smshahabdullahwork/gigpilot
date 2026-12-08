"""Job parsing entry point: regex pre-pass, then the LLM for whatever is left."""

import logging
from dataclasses import dataclass

from app.llm import LLMClient, LLMError
from app.parsing.llm import ParseError, llm_extract
from app.parsing.regex import regex_prepass
from app.parsing.schema import ClientStats, ParsedJob

logger = logging.getLogger(__name__)


@dataclass
class ParseOutcome:
    parsed: ParsedJob
    used_llm: bool
    error: str | None = None


def merge(exact: ParsedJob, llm: ParsedJob) -> ParsedJob:
    """Combine both passes. Regex values are read straight off the page, so they win;
    the LLM fills the gaps. Skills are the union, regex order first."""
    merged = llm.model_copy(deep=True)
    for field in ("budget", "duration", "level", "proposals", "connects", "remote", "title"):
        value = getattr(exact, field)
        if value is not None:
            setattr(merged, field, value)

    client = llm.client.model_dump()
    client.update(exact.client.model_dump(exclude_none=True))
    merged.client = ClientStats.model_validate(client)

    merged.skills = list(dict.fromkeys([*exact.skills, *llm.skills]))
    return merged


def parse_job(text: str, client: LLMClient | None = None) -> ParseOutcome:
    """Parse one posting. Without a client, or when the LLM fails, return the regex result
    so a flaky provider never blocks ingest."""
    exact = regex_prepass(text)
    if client is None:
        return ParseOutcome(parsed=exact, used_llm=False)
    try:
        from_llm = llm_extract(text, client, hints=exact)
    except (LLMError, ParseError) as exc:
        logger.warning("LLM job parse failed, keeping regex fields: %s", exc)
        return ParseOutcome(parsed=exact, used_llm=False, error=str(exc))
    return ParseOutcome(parsed=merge(exact, from_llm), used_llm=True)
