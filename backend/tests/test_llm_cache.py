from datetime import timedelta

from sqlmodel import Session

from app.llm.cache import DbPromptCache, cache_key
from app.models import LLMCacheEntry
from app.models._base import utcnow


def test_key_changes_with_any_part():
    base = cache_key("m", "sys", "prompt")
    assert base == cache_key("m", "sys", "prompt")
    assert (
        len(
            {
                base,
                cache_key("m2", "sys", "prompt"),
                cache_key("m", "s", "prompt"),
                cache_key("m", "sys", "other"),
            }
        )
        == 4
    )


def test_key_separates_system_from_prompt():
    assert cache_key("m", "ab", "c") != cache_key("m", "a", "bc")
    assert cache_key("m", None, "x") == cache_key("m", "", "x")


def test_miss_then_hit(engine):
    cache = DbPromptCache(engine)
    assert cache.get("k") is None
    cache.set("k", "answer")
    assert cache.get("k") == "answer"


def test_set_replaces_and_refreshes(engine):
    cache = DbPromptCache(engine)
    cache.set("k", "old")
    cache.set("k", "new")
    assert cache.get("k") == "new"


def test_expired_entries_are_dropped(engine):
    with Session(engine) as session:
        session.add(LLMCacheEntry(key="k", text="stale", created_at=utcnow() - timedelta(hours=30)))
        session.commit()
    cache = DbPromptCache(engine, ttl=timedelta(hours=24))
    assert cache.get("k") is None
    with Session(engine) as session:
        assert session.get(LLMCacheEntry, "k") is None
