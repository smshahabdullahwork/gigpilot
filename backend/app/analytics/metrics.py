"""Pure metric functions over SentProposal records. No database access here."""

from collections.abc import Sequence

from app.analytics.records import SentProposal
from app.analytics.schema import NicheOutcomes, Outcomes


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
