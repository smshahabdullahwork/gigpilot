"""Pure metric functions over SentProposal records. No database access here."""

from collections.abc import Sequence

from app.analytics.records import SentProposal
from app.analytics.schema import Outcomes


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
