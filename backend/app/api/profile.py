from collections.abc import Callable
from dataclasses import asdict
from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlmodel import Session, select

from app.config import get_settings
from app.db import get_session
from app.models import ProfileItem
from app.profile.chunking import chunk_text
from app.profile.embeddings import get_embedder
from app.profile.extract import (
    ExtractError,
    fetch_github_readme,
    markdown_title,
    parse_github_repo,
    pdf_to_text,
)
from app.profile.store import ProfileStore, make_client
from app.schemas.profile import (
    GithubImport,
    NoteCreate,
    ProfileItemRead,
    ProfileKind,
    SearchResult,
)
from app.services.profile import add_item, delete_item

router = APIRouter(prefix="/profile", tags=["profile"])

SessionDep = Annotated[Session, Depends(get_session)]
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


@lru_cache
def _cached_client(path: str):
    return make_client(path)


def get_store() -> ProfileStore:
    """The Chroma-backed store. Overridden in tests."""
    s = get_settings()
    return ProfileStore(_cached_client(s.chroma_path), get_embedder(s))


StoreDep = Annotated[ProfileStore, Depends(get_store)]


def get_readme_fetcher():
    """Fetches a GitHub README. Overridden in tests."""
    return fetch_github_readme


FetcherDep = Annotated[Callable[[str, str], str], Depends(get_readme_fetcher)]


def _read(item: ProfileItem) -> ProfileItemRead:
    return ProfileItemRead(
        id=item.id,  # type: ignore[arg-type]
        kind=item.kind,
        title=item.title,
        source=item.source,
        created_at=item.created_at,
        chunk_count=len(chunk_text(item.content)),
    )


@router.post("/cv", response_model=ProfileItemRead, status_code=status.HTTP_201_CREATED)
async def upload_cv(
    session: SessionDep, store: StoreDep, file: Annotated[UploadFile, File()]
) -> ProfileItemRead:
    """Upload a CV as a PDF. Uploading again replaces the previous CV."""
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "file larger than 10 MB")
    try:
        text = pdf_to_text(data)
    except ExtractError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
    item, _ = add_item(session, store, kind="cv", title="CV", content=text, source="cv")
    return _read(item)


@router.post("/notes", response_model=ProfileItemRead, status_code=status.HTTP_201_CREATED)
def add_notes(data: NoteCreate, session: SessionDep, store: StoreDep) -> ProfileItemRead:
    """Add markdown project notes. A title is taken from the first heading if not given."""
    title = data.title or markdown_title(data.content, "Project notes")
    item, _ = add_item(
        session, store, kind="project", title=title, content=data.content, source=f"note:{title}"
    )
    return _read(item)


@router.post("/github", response_model=ProfileItemRead, status_code=status.HTTP_201_CREATED)
def import_github_readme(
    data: GithubImport, session: SessionDep, store: StoreDep, fetch: FetcherDep
) -> ProfileItemRead:
    """Import a public GitHub repo's README. Importing again refreshes it."""
    try:
        owner, repo = parse_github_repo(data.url)
        text = fetch(owner, repo)
    except ExtractError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
    if not text.strip():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "README is empty")
    item, _ = add_item(
        session,
        store,
        kind="readme",
        title=f"{owner}/{repo}",
        content=text,
        source=f"github:{owner}/{repo}".lower(),
    )
    return _read(item)


@router.get("/items", response_model=list[ProfileItemRead])
def list_items(session: SessionDep, store: StoreDep, kind: ProfileKind | None = None):
    stmt = select(ProfileItem).order_by(ProfileItem.id)  # type: ignore[arg-type]
    if kind:
        stmt = stmt.where(ProfileItem.kind == kind.value)
    return [_read(i) for i in session.exec(stmt).all()]


@router.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "No such item"}},
)
def remove_item(item_id: int, session: SessionDep, store: StoreDep) -> None:
    item = session.get(ProfileItem, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "profile item not found")
    delete_item(session, store, item)


@router.get("/search", response_model=list[SearchResult])
def search_profile(
    store: StoreDep,
    q: Annotated[str, Query(min_length=1, max_length=500)],
    limit: Annotated[int, Query(ge=1, le=20)] = 5,
    kind: ProfileKind | None = None,
) -> list[SearchResult]:
    """Find the portfolio chunks closest to a query."""
    hits = store.search(q, limit=limit, kind=kind.value if kind else None)
    return [SearchResult(**asdict(h)) for h in hits]
