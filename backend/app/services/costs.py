from datetime import date, timedelta

from pydantic import BaseModel
from sqlmodel import Session, select

from app.models import LLMCall
from app.models._base import utcnow


class DayCost(BaseModel):
    day: date
    calls: int = 0
    cached_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0


class CostReport(BaseModel):
    days: list[DayCost]  # oldest first, one entry per day including quiet ones
    total_calls: int
    total_cached_calls: int
    total_cost_usd: float
    today_cost_usd: float


def daily_costs(session: Session, days: int = 7) -> CostReport:
    """LLM spend per UTC day for the last `days` days, today included."""
    today = utcnow().date()
    start = today - timedelta(days=days - 1)
    midnight = utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    since = midnight - timedelta(days=days - 1)
    buckets = {
        start + timedelta(days=i): DayCost(day=start + timedelta(days=i)) for i in range(days)
    }
    rows = session.exec(select(LLMCall).where(LLMCall.created_at >= since)).all()
    for call in rows:
        bucket = buckets.get(call.created_at.date())
        if bucket is None:
            continue
        bucket.calls += 1
        bucket.cached_calls += int(call.cached)
        bucket.prompt_tokens += call.prompt_tokens
        bucket.completion_tokens += call.completion_tokens
        bucket.cost_usd += call.cost_usd
    ordered = list(buckets.values())
    return CostReport(
        days=ordered,
        total_calls=sum(d.calls for d in ordered),
        total_cached_calls=sum(d.cached_calls for d in ordered),
        total_cost_usd=sum(d.cost_usd for d in ordered),
        today_cost_usd=buckets[today].cost_usd,
    )
