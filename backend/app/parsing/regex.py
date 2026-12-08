"""Cheap, deterministic extraction for fields that follow fixed page layouts.

Anything found here is exact, so it saves LLM tokens and beats LLM guesses on numbers.
"""

import re

from app.parsing.schema import Budget, BudgetType

# A money token: currency marker, number with optional thousands commas, optional "k".
_MONEY = r"((?:US\$|\$|£|€|PKR|Rs\.?)\s?\d[\d,]*(?:\.\d+)?\s?[kK]?\b)"
_MONEY_PARTS = re.compile(r"(US\$|\$|£|€|PKR|Rs\.?)\s?(\d[\d,]*(?:\.\d+)?)\s?([kK]?)")
_CURRENCIES = {"$": "USD", "US$": "USD", "£": "GBP", "€": "EUR", "PKR": "PKR", "Rs": "PKR"}

_FIXED = re.compile(
    r"(?:fixed[- ]price\b[^\n$£€]*?|est(?:imated)?\.?\s*budget:?\s*|budget:?\s*)" + _MONEY,
    re.IGNORECASE,
)
_FIXED_AFTER = re.compile(_MONEY + r"\s*(?:\n\s*)?fixed[- ]price", re.IGNORECASE)

# Ranges use a hyphen, the en dash Upwork prints (–) or the word "to".
_RANGE = _MONEY + r"(?:\s*(?:-|–|to)\s*" + _MONEY + r")?"
_HOURLY = re.compile(r"hourly(?: rate)?\s*[:\-–]?\s*" + _RANGE, re.IGNORECASE)
_HOURLY_AFTER = re.compile(
    _RANGE + r"\s*(?:\n\s*)?(?:hourly|/\s*h(?:ou)?r\b|per hour)", re.IGNORECASE
)


def parse_money(token: str) -> tuple[float, str]:
    """``"$1.5k"`` -> ``(1500.0, "USD")``; ``"Rs. 50,000"`` -> ``(50000.0, "PKR")``."""
    match = _MONEY_PARTS.search(token)
    if match is None:
        raise ValueError(f"not a money amount: {token!r}")
    symbol, number, k = match.groups()
    amount = float(number.replace(",", ""))
    if k:
        amount *= 1000
    return amount, _CURRENCIES[symbol.rstrip(".")]


def extract_budget(text: str) -> Budget | None:
    """Find an hourly range (``Hourly: $25-$40``) or a fixed budget (``Est. Budget: $500``)."""
    hourly = _HOURLY.search(text) or _HOURLY_AFTER.search(text)
    if hourly:
        low, currency = parse_money(hourly.group(1))
        high = parse_money(hourly.group(2))[0] if hourly.group(2) else low
        return Budget(type=BudgetType.HOURLY, min=low, max=high, currency=currency)

    match = _FIXED.search(text) or _FIXED_AFTER.search(text)
    if match:
        amount, currency = parse_money(match.group(1))
        return Budget(type=BudgetType.FIXED, min=amount, max=amount, currency=currency)
    return None
