from datetime import UTC, datetime

from app.analytics.metrics import outcomes
from app.analytics.records import SentProposal

RATES = {"PKR": 1.0, "USD": 280.0, "GBP": 370.0}


def rec(state: str = "sent", niche: str = "Backend", **fields) -> SentProposal:
    """state: sent | replied | hired | lost (no reply) | ghosted (reply, then lost)"""
    defaults = {
        "sent_at": datetime(2026, 12, 1, tzinfo=UTC),
        "replied": state in {"replied", "hired", "ghosted"},
        "hired": state == "hired",
        "lost": state in {"lost", "ghosted"},
    }
    return SentProposal(niche=niche, **(defaults | fields))


def test_rates_are_shares_of_sent():
    result = outcomes([rec("sent"), rec("ghosted"), rec("hired"), rec("lost")])
    assert (result.sent, result.replied, result.hired, result.lost) == (4, 2, 1, 2)
    assert (result.reply_rate, result.win_rate) == (0.5, 0.25)
    assert result.waiting == 1


def test_no_proposals_means_no_rate():
    result = outcomes([])
    assert result.sent == 0
    assert result.reply_rate is None and result.win_rate is None
