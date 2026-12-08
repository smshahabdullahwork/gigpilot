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


def _number(raw: str) -> float:
    return float(raw.replace(",", ""))


def extract_budget(text: str) -> Budget | None:
    """Find a fixed-price budget like ``Fixed-price - Est. Budget: $500``."""
    match = _FIXED.search(text) or _FIXED_AFTER.search(text)
    if match:
        amount = _number(match.group(1))
        return Budget(type=BudgetType.FIXED, min=amount, max=amount)
    return None
