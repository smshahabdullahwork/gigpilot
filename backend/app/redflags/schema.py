from enum import StrEnum

from pydantic import BaseModel, Field, computed_field


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def rank(self) -> int:
        return ("low", "medium", "high").index(self.value)


class RedFlag(BaseModel):
    code: str  # stable id, e.g. "telegram_contact"
    severity: Severity
    reason: str
    evidence: str = Field(default="", description="The posting text that triggered it")
    source: str = "rules"  # rules | llm


class RedFlagReport(BaseModel):
    flags: list[RedFlag] = Field(default_factory=list)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def max_severity(self) -> Severity | None:
        if not self.flags:
            return None
        return max((f.severity for f in self.flags), key=lambda s: s.rank)
