from datetime import timedelta

import pytest

from app.models import LLMCall
from app.models._base import utcnow
from app.services.costs import daily_costs


def add(db, *, ago_days=0, cost=0.0, cached=False, prompt=0, completion=0):
    db.add(
        LLMCall(
            model="m",
            created_at=utcnow() - timedelta(days=ago_days),
            cost_usd=cost,
            cached=cached,
            prompt_tokens=prompt,
            completion_tokens=completion,
        )
    )
    db.commit()


def test_empty_database_has_a_zero_entry_per_day(db):
    report = daily_costs(db, days=3)
    assert len(report.days) == 3
    assert report.total_calls == 0 and report.total_cost_usd == 0
    assert report.days[-1].day == utcnow().date()


def test_calls_are_summed_per_day(db):
    add(db, cost=0.5, prompt=100, completion=20)
    add(db, cost=0.25, prompt=50, completion=10)
    add(db, cached=True)
    today = daily_costs(db, days=7).days[-1]
    assert (today.calls, today.cached_calls) == (3, 1)
    assert (today.prompt_tokens, today.completion_tokens) == (150, 30)
    assert today.cost_usd == pytest.approx(0.75)


def test_totals_and_today(db):
    add(db, cost=1.0)
    add(db, ago_days=2, cost=2.0)
    report = daily_costs(db, days=7)
    assert report.total_cost_usd == pytest.approx(3.0)
    assert report.today_cost_usd == pytest.approx(1.0)
    assert report.total_calls == 2


def test_calls_older_than_the_window_are_ignored(db):
    add(db, ago_days=10, cost=9.0)
    assert daily_costs(db, days=7).total_cost_usd == 0
