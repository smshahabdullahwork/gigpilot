from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class BudgetType(StrEnum):
    FIXED = "fixed"
    HOURLY = "hourly"


class ExperienceLevel(StrEnum):
    ENTRY = "entry"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"


class Budget(BaseModel):
    type: BudgetType
    min: float | None = Field(default=None, ge=0)
    max: float | None = Field(default=None, ge=0)
    currency: str = "USD"

    @model_validator(mode="after")
    def ordered(self) -> "Budget":
        if self.min is not None and self.max is not None and self.min > self.max:
            self.min, self.max = self.max, self.min
        return self


class ClientStats(BaseModel):
    payment_verified: bool | None = None
    rating: float | None = Field(default=None, ge=0, le=5)
    reviews: int | None = Field(default=None, ge=0)
    total_spent: float | None = Field(default=None, ge=0)
    hires: int | None = Field(default=None, ge=0)
    country: str | None = None


class ParsedJob(BaseModel):
    """Structured view of one job posting. Every field is optional: postings vary a lot."""

    title: str | None = None
    budget: Budget | None = None
    skills: list[str] = Field(default_factory=list)
    duration: str | None = None
    level: ExperienceLevel | None = None
    client: ClientStats = Field(default_factory=ClientStats)
    proposals: str | None = None
    connects: int | None = Field(default=None, ge=0)
    remote: bool | None = None
