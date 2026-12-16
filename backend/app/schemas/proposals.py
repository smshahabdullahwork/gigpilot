from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from app.proposals.schema import ProposalDraft
from app.proposals.status import ProposalStatus, next_statuses


class ProjectUsed(BaseModel):
    item_id: int
    title: str
    kind: str


class CritiqueRead(BaseModel):
    specificity: int
    relevance: int
    cliches: int
    length: int
    overall: float
    issues: list[str] = []


class ProposalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    body: str
    status: str
    parts: ProposalDraft | None = None
    tone: str | None = None
    length: str | None = None
    projects_used: list[ProjectUsed] | None = None
    critique: CritiqueRead | None = None
    first_score: float | None = None
    revisions: int = 0
    created_at: datetime
    sent_at: datetime | None = None
    replied_at: datetime | None = None
    closed_at: datetime | None = None
    connects_spent: int | None = None
    earned_amount: float | None = None
    earned_currency: str | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def next_statuses(self) -> list[ProposalStatus]:
        """Where the proposal can go from its current status."""
        return next_statuses(self.status)


class ProposalUpdate(BaseModel):
    body: str = Field(min_length=1, max_length=10_000)

    @field_validator("body")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("body must not be blank")
        return v


class StatusChange(BaseModel):
    status: ProposalStatus


class OutcomeUpdate(BaseModel):
    """What a bid cost and earned. Leave a field out to keep its current value."""

    connects_spent: int | None = Field(default=None, ge=0, le=1000)
    earned_amount: float | None = Field(default=None, ge=0, le=10_000_000, allow_inf_nan=False)
    earned_currency: str = Field(default="USD", min_length=3, max_length=3)

    @field_validator("earned_currency")
    @classmethod
    def upper(cls, v: str) -> str:
        return v.upper()
