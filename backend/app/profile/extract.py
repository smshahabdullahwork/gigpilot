import io
import re
from urllib.parse import urlparse

import httpx
from pypdf import PdfReader
from pypdf.errors import PyPdfError


class ExtractError(ValueError):
    """The input could not be turned into text."""


def pdf_to_text(data: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(data))
        text = "\n\n".join((page.extract_text() or "") for page in reader.pages)
    except (PyPdfError, ValueError, OSError) as exc:
        raise ExtractError(f"could not read PDF: {exc}") from exc
    if not text.strip():
        raise ExtractError("PDF has no extractable text (scanned image?)")
    return text


def markdown_title(text: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else fallback


_REPO = re.compile(r"^/(?P<owner>[\w.-]+)/(?P<repo>[\w.-]+?)(?:\.git)?/?$")


def parse_github_repo(url: str) -> tuple[str, str]:
    parsed = urlparse(url.strip())
    if parsed.netloc.lower() not in {"github.com", "www.github.com"}:
        raise ExtractError("not a github.com repository URL")
    m = _REPO.match(parsed.path)
    if not m:
        raise ExtractError("expected https://github.com/<owner>/<repo>")
    return m["owner"], m["repo"]


def fetch_github_readme(owner: str, repo: str, client: httpx.Client | None = None) -> str:
    """Raw README text via the GitHub API (public repos, no token needed)."""
    own = client is None
    http = client or httpx.Client(timeout=15.0)
    try:
        resp = http.get(
            f"https://api.github.com/repos/{owner}/{repo}/readme",
            headers={"Accept": "application/vnd.github.raw+json"},
        )
    except httpx.HTTPError as exc:
        raise ExtractError(f"could not reach GitHub: {exc}") from exc
    finally:
        if own:
            http.close()
    if resp.status_code == 404:
        raise ExtractError(f"no README found for {owner}/{repo}")
    if resp.status_code != 200:
        raise ExtractError(f"GitHub returned {resp.status_code}")
    return resp.text
