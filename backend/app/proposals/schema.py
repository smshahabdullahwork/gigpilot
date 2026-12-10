from enum import StrEnum

from pydantic import BaseModel, Field


class Tone(StrEnum):
    PROFESSIONAL = "professional"
    FRIENDLY = "friendly"
    CONCISE = "concise"


class Length(StrEnum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"

    @property
    def max_words(self) -> int:
        return {"short": 90, "medium": 150, "long": 230}[self.value]


class ProposalOptions(BaseModel):
    tone: Tone = Tone.PROFESSIONAL
    length: Length = Length.MEDIUM
    # The freelancer's own notes on how to pitch, in English, Roman Urdu or Urdu.
    brief: str | None = Field(default=None, max_length=2000)


class ProposalDraft(BaseModel):
    """The four parts of a proposal, kept apart so the editor can show and rewrite each."""

    hook: str
    proof: str
    plan: str
    question: str

    @property
    def body(self) -> str:
        return "\n\n".join([self.hook, self.proof, self.plan, self.question])
