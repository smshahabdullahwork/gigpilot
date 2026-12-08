import hashlib
import re
import unicodedata

_WHITESPACE = re.compile(r"\s+")

# Lines that change every time the same job page is viewed: relative timestamps,
# live proposal counts and "last viewed" activity. They must not affect the hash.
_VOLATILE_LINE = re.compile(
    r"^\s*(?:"
    r"(?:posted|reposted)\s+.*\bago\b"
    r"|\d+\s+(?:second|minute|hour|day|week|month)s?\s+ago"
    r"|proposals?:.*"
    r"|last viewed by client:.*"
    r"|interviewing:.*"
    r"|invites sent:.*"
    r"|unanswered invites:.*"
    r"|\d+\s+(?:applicants?|people clicked apply).*"
    r")\s*$",
    re.IGNORECASE | re.MULTILINE,
)


def strip_volatile_lines(text: str) -> str:
    return _VOLATILE_LINE.sub("", text)


def normalize_text(text: str) -> str:
    """Fold case, unicode forms and whitespace so re-captures of a job compare equal."""
    text = unicodedata.normalize("NFKC", text).casefold()
    return _WHITESPACE.sub(" ", text).strip()


def content_hash(text: str) -> str:
    """Stable sha256 of the job text, used to spot the same posting captured twice."""
    stable = normalize_text(strip_volatile_lines(text))
    return hashlib.sha256(stable.encode("utf-8")).hexdigest()
