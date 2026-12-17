import hashlib
from datetime import timedelta
from typing import Protocol

from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.models import LLMCacheEntry
from app.models._base import utcnow


class PromptCache(Protocol):
    def get(self, key: str) -> str | None: ...

    def set(self, key: str, text: str) -> None: ...


def cache_key(model: str, system: str | None, prompt: str) -> str:
    """Stable key: the same model, system prompt and prompt always map to the same entry."""
    raw = "\x1f".join((model, system or "", prompt))
    return hashlib.sha256(raw.encode()).hexdigest()


class DbPromptCache:
    """Prompt cache in the app database, so answers survive restarts. Entries expire after `ttl`."""

    def __init__(self, engine: Engine, ttl: timedelta = timedelta(hours=24)) -> None:
        self.engine = engine
        self.ttl = ttl

    def get(self, key: str) -> str | None:
        with Session(self.engine) as session:
            entry = session.get(LLMCacheEntry, key)
            if entry is None:
                return None
            created = entry.created_at
            if created.tzinfo is None:
                created = created.replace(tzinfo=utcnow().tzinfo)
            if utcnow() - created > self.ttl:
                session.delete(entry)
                session.commit()
                return None
            return entry.text

    def set(self, key: str, text: str) -> None:
        with Session(self.engine) as session:
            entry = session.get(LLMCacheEntry, key)
            if entry is None:
                session.add(LLMCacheEntry(key=key, text=text))
            else:
                entry.text = text
                entry.created_at = utcnow()
                session.add(entry)
            session.commit()
