from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from app.models._base import utcnow


class Proposal(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    job_id: int = Field(foreign_key="job.id", index=True)
    body: str
    status: str = "draft"
    created_at: datetime = Field(default_factory=utcnow)
    # The four parts (hook, proof, plan, question) so the editor can rewrite each one.
    parts: dict[str, str] | None = Field(default=None, sa_column=Column(JSON))
    tone: str | None = None
    length: str | None = None
    # Portfolio items the proof was built from: [{item_id, title, kind}].
    projects_used: list[dict[str, Any]] | None = Field(default=None, sa_column=Column(JSON))
    # Critic scores of the saved draft, the score it started from, and how many revisions it got.
    critique: dict[str, Any] | None = Field(default=None, sa_column=Column(JSON))
    first_score: float | None = None
    revisions: int = 0
    # When the proposal went out, got an answer and was won or lost. The status alone forgets
    # this: a lost proposal may or may not have had a reply first.
    sent_at: datetime | None = Field(default=None, index=True)
    replied_at: datetime | None = None
    closed_at: datetime | None = None
    # What the bid cost and what it brought in, in the currency the client paid.
    connects_spent: int | None = None
    earned_amount: float | None = None
    earned_currency: str | None = None
