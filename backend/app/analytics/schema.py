from pydantic import BaseModel, Field


class Outcomes(BaseModel):
    """Counts over sent proposals. Rates are None, not 0, when nothing was sent."""

    sent: int
    replied: int
    hired: int
    lost: int
    waiting: int = Field(description="Sent, no reply and not closed yet")
    reply_rate: float | None = Field(description="replied / sent, 0 to 1")
    win_rate: float | None = Field(description="hired / sent, 0 to 1")


class NicheOutcomes(Outcomes):
    niche: str


class MonthEarnings(BaseModel):
    month: str = Field(description="YYYY-MM, when the job was won")
    pkr: float


class Earnings(BaseModel):
    total_pkr: float
    by_month: list[MonthEarnings]
    unconverted: list[str] = Field(
        description="Currencies left out of the totals because PKR_RATES has no rate for them"
    )


class ConnectsRoi(BaseModel):
    """Only covers proposals with connects recorded, so other platforms don't inflate it."""

    proposals: int
    connects: int
    cost_pkr: float | None = Field(description="None when PKR_RATES has no USD rate")
    earned_pkr: float
    earned_per_connect_pkr: float | None
    roi: float | None = Field(description="(earned - cost) / cost; -1 means nothing came back")
    missing_connects: int = Field(description="Sent proposals with no connects recorded")


class AnalyticsReport(BaseModel):
    outcomes: Outcomes
    niches: list[NicheOutcomes]
    connects: ConnectsRoi
    earnings: Earnings
