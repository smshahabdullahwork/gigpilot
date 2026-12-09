from pydantic import BaseModel, Field, computed_field

CRITERIA = ("skill_fit", "budget", "client_quality", "competition")

# How much each criterion counts toward the overall score. Sums to 1.
WEIGHTS: dict[str, float] = {
    "skill_fit": 0.4,
    "budget": 0.2,
    "client_quality": 0.25,
    "competition": 0.15,
}


class CriterionScore(BaseModel):
    """One rubric line: a 0-10 score and the reason in plain words."""

    score: float = Field(ge=0, le=10)
    reason: str


class JobAnalysis(BaseModel):
    skill_fit: CriterionScore
    budget: CriterionScore
    client_quality: CriterionScore
    competition: CriterionScore

    @computed_field  # type: ignore[prop-decorator]
    @property
    def overall(self) -> float:
        total = sum(getattr(self, name).score * w for name, w in WEIGHTS.items())
        return round(total, 1)
