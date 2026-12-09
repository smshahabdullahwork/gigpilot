from dataclasses import dataclass

from app.parsing.schema import ParsedJob
from app.profile.store import ProfileStore

MAX_PROJECTS = 3
MIN_SCORE = 0.05  # ignore hits that are barely related
SEARCH_DEPTH = 12  # chunks to fetch so that several different items can surface
EXCERPT_CHARS = 400


@dataclass
class RelevantProject:
    item_id: int
    title: str
    kind: str
    excerpt: str
    score: float


def build_query(title: str | None, parsed: ParsedJob | None, raw_text: str) -> str:
    """Search text for the portfolio: title and skills carry the signal, then the posting."""
    parts = [title or ""]
    if parsed:
        parts.append(" ".join(parsed.skills))
    parts.append(raw_text[:1500])
    return "\n".join(p for p in parts if p)


def pick_projects(
    store: ProfileStore, query: str, limit: int = MAX_PROJECTS
) -> list[RelevantProject]:
    """The best-matching 2-3 distinct portfolio items, one best chunk each. CV chunks only fill
    in when there are not enough projects, since a CV line proves less than a real project."""
    best: dict[int, RelevantProject] = {}
    for hit in store.search(query, limit=SEARCH_DEPTH):
        if hit.score < MIN_SCORE or hit.item_id in best:
            continue
        best[hit.item_id] = RelevantProject(
            item_id=hit.item_id,
            title=hit.title,
            kind=hit.kind,
            excerpt=hit.text[:EXCERPT_CHARS],
            score=hit.score,
        )
    ranked = sorted(best.values(), key=lambda p: (p.kind == "cv", -p.score))
    return ranked[:limit]
