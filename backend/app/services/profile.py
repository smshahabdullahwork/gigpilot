from sqlmodel import Session, select

from app.models import ProfileItem
from app.profile.chunking import chunk_text
from app.profile.store import ProfileStore


def add_item(
    session: Session,
    store: ProfileStore,
    *,
    kind: str,
    title: str,
    content: str,
    source: str | None = None,
) -> tuple[ProfileItem, int]:
    """Store an item and index its chunks. Re-adding the same kind+source replaces it."""
    if source:
        stmt = select(ProfileItem).where(ProfileItem.kind == kind, ProfileItem.source == source)
        for old in session.exec(stmt).all():
            store.delete(old.id)  # type: ignore[arg-type]
            session.delete(old)
    chunks = chunk_text(content)
    item = ProfileItem(kind=kind, title=title, content=content, source=source)
    session.add(item)
    session.commit()
    session.refresh(item)
    store.add(item.id, kind, title, chunks)  # type: ignore[arg-type]
    return item, len(chunks)


def delete_item(session: Session, store: ProfileStore, item: ProfileItem) -> None:
    store.delete(item.id)  # type: ignore[arg-type]
    session.delete(item)
    session.commit()
