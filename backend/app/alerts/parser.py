import re

from app.alerts.schema import AlertEmail
from app.ingest.platforms import Platform, platform_from_url
from app.schemas.jobs import MIN_JOB_TEXT, JobCreate

# A line like this closes one job in a digest email.
END_OF_JOB = re.compile(r"^(view|see|open)( this)? (job|posting|details)\b|^apply now\b", re.I)
BOILERPLATE = re.compile(
    r"unsubscribe|you(?: a|')re receiving|manage (your )?(alert|notification|email)"
    r"|new jobs? (matching|for you)|jobs? (alert|recommendations?)|privacy policy|update your",
    re.I,
)
SENDER_PLATFORMS = {
    "upwork": Platform.UPWORK,
    "linkedin": Platform.LINKEDIN,
    "fiverr": Platform.FIVERR,
}
JOB_LINK = re.compile(r"/(jobs?|requests?)/", re.I)


def platform_from_sender(sender: str) -> Platform | None:
    lowered = sender.lower()
    for name, platform in SENDER_PLATFORMS.items():
        if name in lowered:
            return platform
    return None


def _job_links(links: list[str], platform: Platform | None) -> list[str]:
    found = [u for u in links if JOB_LINK.search(u)]
    if platform is not None:
        found = [u for u in found if platform_from_url(u) in (platform, Platform.OTHER)] or found
    return found


def _split_blocks(text: str) -> list[str]:
    blocks: list[list[str]] = [[]]
    for raw in text.splitlines():
        line = raw.strip()
        if END_OF_JOB.match(line):
            blocks.append([])
        elif line and not BOILERPLATE.search(line):
            blocks[-1].append(line)
    return ["\n".join(b) for b in blocks if b]


def parse_alert(email: AlertEmail) -> list[JobCreate]:
    """Split an alert email into the jobs it lists; non-job emails give an empty list."""
    platform = platform_from_sender(email.sender)
    blocks = [b for b in _split_blocks(email.text) if len(b) >= MIN_JOB_TEXT]
    links = _job_links(email.links, platform)
    # Links only line up with blocks when each job has exactly one.
    paired = len(links) == len(blocks)
    jobs = []
    for i, block in enumerate(blocks):
        jobs.append(
            JobCreate(
                raw_text=block,
                url=links[i] if paired else None,
                title=block.splitlines()[0][:300],
                platform=platform,
            )
        )
    return jobs
