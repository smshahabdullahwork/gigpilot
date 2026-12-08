import re
from enum import StrEnum
from urllib.parse import urlsplit


class Platform(StrEnum):
    UPWORK = "upwork"
    FIVERR = "fiverr"
    LINKEDIN = "linkedin"
    FREELANCER = "freelancer"
    PEOPLEPERHOUR = "peopleperhour"
    OTHER = "other"


HOST_PLATFORMS: dict[str, Platform] = {
    "upwork.com": Platform.UPWORK,
    "fiverr.com": Platform.FIVERR,
    "linkedin.com": Platform.LINKEDIN,
    "lnkd.in": Platform.LINKEDIN,
    "freelancer.com": Platform.FREELANCER,
    "peopleperhour.com": Platform.PEOPLEPERHOUR,
}

# Phrases that only show up in text copied from a given marketplace's job page.
TEXT_CUES: list[tuple[Platform, re.Pattern[str]]] = [
    (
        Platform.UPWORK,
        re.compile(
            r"\bupwork\b|\bconnects? to submit\b|\bpayment method verified\b"
            r"|\bproposals:\s*(less than )?\d|\bactivity on this job\b",
            re.IGNORECASE,
        ),
    ),
    (
        Platform.FIVERR,
        re.compile(r"\bfiverr\b|\bbuyer request\b|\bbrief(s)? from buyers?\b", re.IGNORECASE),
    ),
    (
        Platform.LINKEDIN,
        re.compile(
            r"\blinkedin\b|\beasy apply\b|\bpeople clicked apply\b|\bmeet the hiring team\b",
            re.IGNORECASE,
        ),
    ),
    (Platform.FREELANCER, re.compile(r"\bfreelancer\.com\b|\bplace a bid\b", re.IGNORECASE)),
    (Platform.PEOPLEPERHOUR, re.compile(r"\bpeopleperhour\b", re.IGNORECASE)),
]


def platform_from_text(text: str) -> Platform | None:
    """Guess the marketplace from cues in pasted job text; None if nothing matches."""
    for platform, pattern in TEXT_CUES:
        if pattern.search(text):
            return platform
    return None


def detect_platform(text: str, url: str | None = None) -> Platform:
    """Prefer the link host, then text cues, then ``OTHER``."""
    from_url = platform_from_url(url)
    if from_url is not None and from_url is not Platform.OTHER:
        return from_url
    return platform_from_text(text) or from_url or Platform.OTHER


def platform_from_url(url: str | None) -> Platform | None:
    """Map a job link to the marketplace it came from, or None if there is no link."""
    if not url:
        return None
    if "://" not in url:
        url = "https://" + url
    host = (urlsplit(url).hostname or "").lower()
    for domain, platform in HOST_PLATFORMS.items():
        if host == domain or host.endswith("." + domain):
            return platform
    return Platform.OTHER
