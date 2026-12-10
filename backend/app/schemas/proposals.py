from datetime import datetime

from pydantic import BaseModel, ConfigDict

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
