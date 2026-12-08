"""Job parsing entry point: regex pre-pass, then the LLM for whatever is left."""

from app.parsing.schema import ClientStats, ParsedJob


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
