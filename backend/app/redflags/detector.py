import logging

from app.llm import LLMClient, LLMError
from app.parsing.llm import ParseError
from app.redflags.llm import llm_flags
from app.redflags.rules import run_rules
from app.redflags.schema import RedFlagReport

logger = logging.getLogger(__name__)


def detect_red_flags(text: str, client: LLMClient | None = None) -> RedFlagReport:
    """Rules first, then the LLM as a second opinion. A rule hit wins over an LLM flag with
    the same code, and an LLM failure just leaves the rule result."""
    report = run_rules(text)
    if client is None:
        return report
    try:
        extra = llm_flags(text, client)
    except (LLMError, ParseError) as exc:
        logger.warning("LLM red-flag pass failed, keeping rule flags: %s", exc)
        return report
    seen = {f.code for f in report.flags}
    for flag in extra:
        if flag.code not in seen:
            report.flags.append(flag)
            seen.add(flag.code)
    report.flags.sort(key=lambda f: -f.severity.rank)
    return report
