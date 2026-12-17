from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from app.models._base import utcnow


class Job(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    client_id: int | None = Field(default=None, foreign_key="client.id")
    title: str | None = None
    raw_text: str
    url: str | None = None
    canonical_url: str | None = Field(default=None, index=True)
    platform: str | None = Field(default=None, index=True)
    content_hash: str | None = Field(default=None, index=True, unique=True)
    seen_count: int = 1
    created_at: datetime = Field(default_factory=utcnow, index=True)
    last_seen_at: datetime = Field(default_factory=utcnow)
    # ParsedJob as JSON; kept loose here so the parser schema can evolve without migrations.
    parsed: dict[str, Any] | None = Field(default=None, sa_column=Column(JSON))
    parsed_at: datetime | None = None
    parsed_with_llm: bool = False
    # JobAnalysis (rubric scores with reasons) as JSON.
    analysis: dict[str, Any] | None = Field(default=None, sa_column=Column(JSON))
    analyzed_at: datetime | None = None
    # RedFlagReport as JSON from the scam check run with the analysis.
    red_flags: dict[str, Any] | None = Field(default=None, sa_column=Column(JSON))
    # When a Telegram alert went out for this job; set once so re-analysing never re-alerts.
    notified_at: datetime | None = None
