from pydantic import BaseModel, Field

CRITERIA = ("specificity", "relevance", "cliches", "length")


class Critique(BaseModel):
    """Scores for a draft, each 0-10 where higher is better, plus what to fix."""

    specificity: int = Field(ge=0, le=10)
    relevance: int = Field(ge=0, le=10)
    cliches: int = Field(ge=0, le=10)  # 10 = no cliches
    length: int = Field(ge=0, le=10)
    issues: list[str] = []

    @property
    def overall(self) -> float:
        return round(sum(getattr(self, c) for c in CRITERIA) / len(CRITERIA), 1)

    def weakest(self) -> str:
        return min(CRITERIA, key=lambda c: getattr(self, c))
