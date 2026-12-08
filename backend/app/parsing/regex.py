"""Cheap, deterministic extraction for fields that follow fixed page layouts.

Anything found here is exact, so it saves LLM tokens and beats LLM guesses on numbers.
"""

import re

from app.parsing.schema import Budget, BudgetType, ClientStats, ExperienceLevel, ParsedJob
from app.parsing.skills import extract_skills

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


# Checked in order: explicit Upwork tiers first, then generic seniority words.
_LEVELS: list[tuple[ExperienceLevel, re.Pattern[str]]] = [
    (ExperienceLevel.EXPERT, re.compile(r"^\s*expert\s*$", re.IGNORECASE | re.MULTILINE)),
    (
        ExperienceLevel.INTERMEDIATE,
        re.compile(r"^\s*intermediate\s*$", re.IGNORECASE | re.MULTILINE),
    ),
    (ExperienceLevel.ENTRY, re.compile(r"^\s*entry level\s*$", re.IGNORECASE | re.MULTILINE)),
    (
        ExperienceLevel.EXPERT,
        re.compile(r"\b(?:expert|senior|lead|principal|mid-senior level)\b", re.IGNORECASE),
    ),
    (
        ExperienceLevel.INTERMEDIATE,
        re.compile(r"\b(?:intermediate|mid[- ]level)\b", re.IGNORECASE),
    ),
    (
        ExperienceLevel.ENTRY,
        re.compile(r"\b(?:entry[- ]level|junior|beginner|associate|internship)\b", re.IGNORECASE),
    ),
]


def extract_level(text: str) -> ExperienceLevel | None:
    """Upwork prints the tier on its own line; elsewhere fall back to seniority words."""
    for level, pattern in _LEVELS:
        if pattern.search(text):
            return level
    return None


_DURATION_BUCKET = re.compile(
    r"\b(less than (?:a|1) month|1 to 3 months|3 to 6 months|more than 6 months)\b",
    re.IGNORECASE,
)
_DURATION_FREE = re.compile(
    r"\b(?:duration|timeline|deadline)\s*[:\-]?\s*(?:of\s+|is\s+|within\s+)?"
    r"(\d+\s*(?:-|to)?\s*\d*\s*(?:day|week|month)s?)\b",
    re.IGNORECASE,
)


def extract_duration(text: str) -> str | None:
    """Return Upwork's duration bucket, or a free-form ``Duration: 2 weeks`` value."""
    bucket = _DURATION_BUCKET.search(text)
    if bucket:
        value = bucket.group(1).lower()
        return "less than 1 month" if value.startswith("less") else value
    free = _DURATION_FREE.search(text)
    if free:
        return re.sub(r"\s+", " ", free.group(1).lower()).strip()
    return None


_PAYMENT = re.compile(r"payment (?:method )?(not )?verified", re.IGNORECASE)
_RATING = re.compile(
    r"(?:rated\s*)?(\d(?:\.\d+)?)\s*(?:of|out of)\s*(?:5\b(?:\s*stars?)?\s*(?:from\s*)?)?"
    r"(?:(\d[\d,]*)\s*reviews?)?",
    re.IGNORECASE,
)


_SPENT = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)\s?([kKmM])?\+?\s*total spent", re.IGNORECASE)
_HIRES = re.compile(r"\b(\d[\d,]*)\s+hires?\b", re.IGNORECASE)


# Client locations seen most on freelance boards. Upwork prints the country on its own
# line in the "About the client" box, so a whole-line match avoids false hits in prose.
COUNTRIES = (
    "United States",
    "United Kingdom",
    "Canada",
    "Australia",
    "Germany",
    "Netherlands",
    "France",
    "Switzerland",
    "Sweden",
    "Ireland",
    "United Arab Emirates",
    "Saudi Arabia",
    "Qatar",
    "Pakistan",
    "India",
    "Singapore",
    "Israel",
    "Spain",
    "Italy",
    "New Zealand",
)
_COUNTRY_LINE = re.compile(
    r"^\s*(" + "|".join(re.escape(c) for c in COUNTRIES) + r")\s*$",
    re.IGNORECASE | re.MULTILINE,
)
_LOCATION = re.compile(r"\b(?:client )?location\s*:\s*([A-Za-z][A-Za-z .'-]{1,40})", re.I)
_ALIASES = {"usa": "United States", "us": "United States", "uk": "United Kingdom"}


def extract_country(text: str) -> str | None:
    line = _COUNTRY_LINE.search(text)
    if line:
        return next(c for c in COUNTRIES if c.lower() == line.group(1).lower())
    label = _LOCATION.search(text)
    if label:
        value = label.group(1).strip().rstrip(".")
        return _ALIASES.get(value.lower(), value)
    return None


def _spent(match: re.Match[str]) -> float:
    amount = float(match.group(1).replace(",", ""))
    scale = {"k": 1_000, "m": 1_000_000}.get((match.group(2) or "").lower(), 1)
    return amount * scale


def extract_client(text: str) -> ClientStats:
    stats = ClientStats()
    payment = _PAYMENT.search(text)
    if payment:
        stats.payment_verified = payment.group(1) is None
    for match in _RATING.finditer(text):
        rating = float(match.group(1))
        if rating <= 5 and (match.group(2) or "out of 5" in match.group(0).lower()):
            stats.rating = rating
            if match.group(2):
                stats.reviews = int(match.group(2).replace(",", ""))
            break
    spent = _SPENT.search(text)
    if spent:
        stats.total_spent = _spent(spent)
    stats.country = extract_country(text)
    hires = _HIRES.search(text)
    if hires:
        stats.hires = int(hires.group(1).replace(",", ""))
    return stats


_PROPOSALS = re.compile(r"proposals\s*:\s*(less than \d+|\d+\s*to\s*\d+|\d+\+?)", re.IGNORECASE)
_APPLICANTS = re.compile(r"\b(over\s+)?(\d[\d,]*)\s+applicants\b", re.IGNORECASE)
_CONNECTS = re.compile(
    r"(?:(\d+)\s+connects?\s+to\s+submit|connects?\s+to\s+submit[^:\n]*:\s*(\d+)"
    r"|send a proposal for:?\s*(\d+)\s+connects?)",
    re.IGNORECASE,
)


def extract_proposals(text: str) -> str | None:
    """Competition level as shown on the page, e.g. ``"5 to 10"`` or ``"100+"``."""
    match = _PROPOSALS.search(text)
    if match:
        return re.sub(r"\s+", " ", match.group(1).lower())
    applicants = _APPLICANTS.search(text)
    if applicants:
        count = applicants.group(2).replace(",", "")
        return f"{count}+" if applicants.group(1) else count
    return None


_ONSITE = re.compile(r"\b(?:on[- ]?site|in[- ]office|hybrid)\b", re.IGNORECASE)
_REMOTE = re.compile(
    r"^\s*worldwide\s*$|\b(?:fully remote|remote[- ]first|work from home|wfh)\b"
    r"|\bremote\b(?!\s+control)",
    re.IGNORECASE | re.MULTILINE,
)


def extract_remote(text: str) -> bool | None:
    """True for remote work, False when the posting asks for on-site or hybrid presence."""
    if _ONSITE.search(text):
        return False
    if _REMOTE.search(text):
        return True
    return None


def extract_connects(text: str) -> int | None:
    match = _CONNECTS.search(text)
    if match is None:
        return None
    return int(next(g for g in match.groups() if g))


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


def regex_prepass(text: str) -> ParsedJob:
    """Every field the page layout gives away for free. The LLM fills in the rest."""
    return ParsedJob(
        budget=extract_budget(text),
        skills=extract_skills(text),
        duration=extract_duration(text),
        level=extract_level(text),
        client=extract_client(text),
        proposals=extract_proposals(text),
        connects=extract_connects(text),
        remote=extract_remote(text),
    )
