from datetime import datetime

from sqlmodel import Field, SQLModel

from app.models._base import utcnow


class ProfileItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    kind: str  # cv, project, readme
    title: str
    content: str
    source: str | None = None
    created_at: datetime = Field(default_factory=utcnow)
