"""Pure metric functions over SentProposal records. No database access here."""

from collections.abc import Sequence

from app.analytics.money import UnknownCurrency, to_pkr
from app.analytics.records import SentProposal
from app.analytics.schema import (
    ConnectsRoi,
    Earnings,
    MonthEarnings,
    NicheOutcomes,
    Outcomes,
)


def _rate(part: int, whole: int) -> float | None:
    return round(part / whole, 4) if whole else None


def outcomes(records: Sequence[SentProposal]) -> Outcomes:
    sent = len(records)
    replied = sum(r.replied for r in records)
    hired = sum(r.hired for r in records)
    return Outcomes(
        sent=sent,
        replied=replied,
        hired=hired,
        lost=sum(r.lost for r in records),
        waiting=sum(not r.replied and not r.lost for r in records),
        reply_rate=_rate(replied, sent),
        win_rate=_rate(hired, sent),
    )


def by_niche(records: Sequence[SentProposal]) -> list[NicheOutcomes]:
    """Outcomes per niche, busiest first: a rate from 1 proposal should not lead the list."""
    groups: dict[str, list[SentProposal]] = {}
    for record in records:
        groups.setdefault(record.niche, []).append(record)
    rows = [
        NicheOutcomes(niche=niche, **outcomes(group).model_dump())
        for niche, group in groups.items()
    ]
    return sorted(rows, key=lambda row: (-row.sent, row.niche))


def _earned_pkr(record: SentProposal, rates: dict[str, float]) -> float:
    return to_pkr(record.earned, record.currency or "USD", rates) if record.earned else 0.0


def _months(first: str, last: str) -> list[str]:
    """Every month from first to last, so a chart shows the quiet ones as gaps."""
    year, month = map(int, first.split("-"))
    months = [first]
    while months[-1] < last:
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        months.append(f"{year:04d}-{month:02d}")
    return months


def earnings(records: Sequence[SentProposal], rates: dict[str, float]) -> Earnings:
    monthly: dict[str, float] = {}
    unconverted: set[str] = set()
    for record in records:
        if not record.earned:
            continue
        try:
            pkr = _earned_pkr(record, rates)
        except UnknownCurrency:
            unconverted.add(record.currency or "USD")
            continue
        month = (record.closed_at or record.sent_at).strftime("%Y-%m")
        monthly[month] = monthly.get(month, 0.0) + pkr
    months = _months(min(monthly), max(monthly)) if monthly else []
    return Earnings(
        total_pkr=round(sum(monthly.values()), 2),
        by_month=[MonthEarnings(month=m, pkr=round(monthly.get(m, 0.0), 2)) for m in months],
        unconverted=sorted(unconverted),
    )


def connects_roi(
    records: Sequence[SentProposal], rates: dict[str, float], connect_price_usd: float
) -> ConnectsRoi:
    paid = [r for r in records if r.connects is not None]
    connects = sum(r.connects or 0 for r in paid)
    earned = earnings(paid, rates).total_pkr
    cost = to_pkr(connects * connect_price_usd, "USD", rates) if "USD" in rates else None
    return ConnectsRoi(
        proposals=len(paid),
        connects=connects,
        cost_pkr=cost,
        earned_pkr=earned,
        earned_per_connect_pkr=round(earned / connects, 2) if connects else None,
        roi=round((earned - cost) / cost, 2) if cost else None,
        missing_connects=len(records) - len(paid),
    )
