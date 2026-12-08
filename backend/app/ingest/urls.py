import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# Query params that only track where a click came from; they never change the job.
TRACKING_PARAMS = {
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "ref",
    "referrer",
    "source",
    "trk",
    "trackingid",
    "refid",
}
TRACKING_PREFIXES = ("utm_",)

# Upwork links carry the job id as ``~0<alnum>`` after an optional title slug.
UPWORK_JOB_ID = re.compile(r"(~0[0-9a-z]+)", re.IGNORECASE)
# LinkedIn puts the numeric id at the end of /jobs/view/<slug>-<id> or in currentJobId.
LINKEDIN_VIEW_ID = re.compile(r"/jobs/view/(?:[^/]*-)?(\d+)$")


def _is_tracking(key: str) -> bool:
    k = key.lower()
    return k in TRACKING_PARAMS or k.startswith(TRACKING_PREFIXES)


def _linkedin_job_id(path: str, query: str) -> str | None:
    match = LINKEDIN_VIEW_ID.search(path)
    if match:
        return match.group(1)
    current = dict(parse_qsl(query)).get("currentJobId", "")
    return current if current.isdigit() else None


def normalize_url(url: str | None) -> str | None:
    """Return a canonical form of a job link so the same posting compares equal.

    Lowercases scheme and host, drops ``www.``, fragments, tracking params and
    trailing slashes, and sorts the remaining query params.
    """
    if url is None:
        return None
    url = url.strip()
    if not url:
        return None
    if "://" not in url:
        url = "https://" + url

    parts = urlsplit(url)
    scheme = "https" if parts.scheme.lower() in ("http", "https") else parts.scheme.lower()
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if parts.port and parts.port not in (80, 443):
        host = f"{host}:{parts.port}"

    path = parts.path.rstrip("/") or ""
    if host.endswith("upwork.com"):
        match = UPWORK_JOB_ID.search(path)
        if match:
            # Title slugs and /freelance-jobs/apply/ variants all point at the same job.
            return f"https://upwork.com/jobs/{match.group(1).lower()}"
    if host.endswith("linkedin.com"):
        job_id = _linkedin_job_id(path, parts.query)
        if job_id:
            return f"https://linkedin.com/jobs/view/{job_id}"

    query = sorted((k, v) for k, v in parse_qsl(parts.query) if not _is_tracking(k))
    return urlunsplit((scheme, host, path, urlencode(query), ""))
