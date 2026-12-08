"""Cheap, deterministic extraction for fields that follow fixed page layouts.

Anything found here is exact, so it saves LLM tokens and beats LLM guesses on numbers.
"""

import re

from app.parsing.schema import Budget, BudgetType

_AMOUNT = r"\$\s?(\d[\d,]*(?:\.\d+)?)"

_FIXED = re.compile(
    r"(?:fixed[- ]price\b[^\n$]*?|est(?:imated)?\.?\s*budget:?\s*|budget:?\s*)" + _AMOUNT,
    re.IGNORECASE,
)
_FIXED_AFTER = re.compile(_AMOUNT + r"\s*(?:\n\s*)?fixed[- ]price", re.IGNORECASE)

# – is the en dash Upwork uses in ranges.
_RANGE = _AMOUNT + r"(?:\s*(?:-|–|to)\s*" + _AMOUNT + r")?"
_HOURLY = re.compile(r"hourly(?: rate)?\s*[:\-–]?\s*" + _RANGE, re.IGNORECASE)
_HOURLY_AFTER = re.compile(
    _RANGE + r"\s*(?:\n\s*)?(?:hourly|/\s*h(?:ou)?r\b|per hour)", re.IGNORECASE
)


def _number(raw: str) -> float:
    return float(raw.replace(",", ""))


def extract_budget(text: str) -> Budget | None:
    """Find an hourly range (``Hourly: $25-$40``) or a fixed budget (``Est. Budget: $500``)."""
    hourly = _HOURLY.search(text) or _HOURLY_AFTER.search(text)
    if hourly:
        low = _number(hourly.group(1))
        high = _number(hourly.group(2)) if hourly.group(2) else low
        return Budget(type=BudgetType.HOURLY, min=low, max=high)

    match = _FIXED.search(text) or _FIXED_AFTER.search(text)
    if match:
        amount = _number(match.group(1))
        return Budget(type=BudgetType.FIXED, min=amount, max=amount)
    return None
