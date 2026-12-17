from datetime import datetime

from sqlmodel import Field, SQLModel

from app.models._base import utcnow


class LLMCall(SQLModel, table=True):
    """One LLM request: what it used and cost. Cached answers are logged too, at zero cost."""

    __tablename__ = "llm_call"

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=utcnow, index=True)
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0
    cached: bool = False


class LLMCacheEntry(SQLModel, table=True):
    """A stored answer, keyed by a hash of the model, system prompt and prompt."""

    __tablename__ = "llm_cache_entry"

    key: str = Field(primary_key=True)
    text: str
    created_at: datetime = Field(default_factory=utcnow)
