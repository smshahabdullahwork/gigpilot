from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.proposals.schema import ProposalDraft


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


class ProposalUpdate(BaseModel):
    body: str = Field(min_length=1, max_length=10_000)

    @field_validator("body")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("body must not be blank")
        return v
