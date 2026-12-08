from datetime import datetime

from sqlmodel import Field, SQLModel

from app.models._base import utcnow


class Proposal(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    job_id: int = Field(foreign_key="job.id", index=True)
    body: str
    status: str = "draft"
    created_at: datetime = Field(default_factory=utcnow)
