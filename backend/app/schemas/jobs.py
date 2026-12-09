from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.analysis.schema import JobAnalysis
from app.ingest.platforms import Platform
from app.parsing.schema import ParsedJob
from app.redflags.schema import RedFlagReport

MIN_JOB_TEXT = 20
MAX_JOB_TEXT = 50_000


class JobCreate(BaseModel):
    """A job captured by the extension, an email alert or a manual paste."""

    raw_text: str = Field(min_length=1, max_length=MAX_JOB_TEXT)
    url: str | None = Field(default=None, max_length=2048)
    title: str | None = Field(default=None, max_length=300)
    platform: Platform | None = None

    @field_validator("raw_text")
    @classmethod
    def text_has_substance(cls, v: str) -> str:
        v = v.strip()
        if len(v) < MIN_JOB_TEXT:
            raise ValueError(f"job text must be at least {MIN_JOB_TEXT} characters")
        return v

    @field_validator("url", "title")
    @classmethod
    def blank_to_none(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        return v or None


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str | None
    raw_text: str
    url: str | None
    canonical_url: str | None
    platform: str | None
    content_hash: str | None
    seen_count: int
    created_at: datetime
    last_seen_at: datetime
    parsed: ParsedJob | None = None
    parsed_at: datetime | None = None
    parsed_with_llm: bool = False
    analysis: JobAnalysis | None = None
    analyzed_at: datetime | None = None
    red_flags: RedFlagReport | None = None


class JobPage(BaseModel):
    items: list[JobRead]
    total: int
    limit: int
    offset: int
