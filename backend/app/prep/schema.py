from pydantic import BaseModel


class InterviewPrep(BaseModel):
    """What to get ready before the client replies."""

    likely_questions: list[str] = []
    clarifying_questions: list[str] = []
