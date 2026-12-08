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
