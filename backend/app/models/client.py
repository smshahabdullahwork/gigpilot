from datetime import datetime

from sqlmodel import Field, SQLModel

from app.models._base import utcnow


class Client(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str | None = None
    platform: str | None = None
    country: str | None = None
    rating: float | None = None
    total_spent: float | None = None
    payment_verified: bool = False
    created_at: datetime = Field(default_factory=utcnow)
