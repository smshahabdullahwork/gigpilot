from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.db import get_session
from app.services.costs import CostReport, daily_costs

router = APIRouter(prefix="/costs", tags=["costs"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("/daily", response_model=CostReport)
def get_daily_costs(
    session: SessionDep,
    days: Annotated[int, Query(ge=1, le=90, description="How many days back, today included")] = 7,
) -> CostReport:
    """LLM tokens and USD cost per day. Cached answers count as calls but cost nothing."""
    return daily_costs(session, days)
