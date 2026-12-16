from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.analytics.metrics import by_niche, connects_roi, earnings, outcomes
from app.analytics.schema import AnalyticsReport
from app.config import get_settings
from app.db import get_session
from app.ingest.platforms import Platform
from app.models._base import utcnow
from app.services.analytics import load_sent

router = APIRouter(prefix="/analytics", tags=["analytics"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("", response_model=AnalyticsReport)
def get_analytics(
    session: SessionDep,
    days: Annotated[
        int | None, Query(ge=1, le=3650, description="Only proposals sent in the last N days")
    ] = None,
    platform: Platform | None = None,
) -> AnalyticsReport:
    """Win and reply rates, niches, connects ROI and PKR earnings over sent proposals."""
    settings = get_settings()
    since = utcnow() - timedelta(days=days) if days else None
    records = load_sent(session, since=since, platform=platform)
    return AnalyticsReport(
        outcomes=outcomes(records),
        niches=by_niche(records),
        connects=connects_roi(records, settings.pkr_rates, settings.connect_price_usd),
        earnings=earnings(records, settings.pkr_rates),
    )
