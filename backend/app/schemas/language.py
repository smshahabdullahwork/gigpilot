from pydantic import BaseModel

from app.language import Language


class JobExplanation(BaseModel):
    job_id: int
    posting_language: Language
    summary_urdu: str
    summary_roman: str
    key_points: list[str] = []
