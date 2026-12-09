from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class ProfileKind(StrEnum):
    CV = "cv"
    PROJECT = "project"
    README = "readme"


class NoteCreate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    content: str = Field(min_length=1, max_length=200_000, description="Markdown project notes")


class GithubImport(BaseModel):
    url: str = Field(max_length=300, description="https://github.com/<owner>/<repo>")


class ProfileItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: str
    title: str
    source: str | None
    created_at: datetime
    chunk_count: int = 0


class SearchResult(BaseModel):
    item_id: int
    kind: str
    title: str
    chunk_index: int
    text: str
    score: float
