import hashlib
import re
import unicodedata

_WHITESPACE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Fold case, unicode forms and whitespace so re-captures of a job compare equal."""
    text = unicodedata.normalize("NFKC", text).casefold()
    return _WHITESPACE.sub(" ", text).strip()


def content_hash(text: str) -> str:
    """Stable sha256 of the job text, used to spot the same posting captured twice."""
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()
