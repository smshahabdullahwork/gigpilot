from datetime import datetime

from sqlmodel import Field, SQLModel

from app.models._base import utcnow


class Job(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    client_id: int | None = Field(default=None, foreign_key="client.id")
    title: str | None = None
    raw_text: str
    url: str | None = None
    platform: str | None = None
    content_hash: str | None = Field(default=None, index=True, unique=True)
    created_at: datetime = Field(default_factory=utcnow)
