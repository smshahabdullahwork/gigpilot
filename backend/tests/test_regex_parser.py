import pytest

from app.parsing.regex import extract_budget
from app.parsing.schema import BudgetType


@pytest.mark.parametrize(
    ("text", "amount"),
    [
        ("Fixed-price - Est. Budget: $500", 500),
        ("Fixed price\nEst. budget: $1,200.50", 1200.5),
        ("Budget: $75", 75),
        ("$300\nFixed-price\nIntermediate", 300),
        ("Estimated budget $2,000", 2000),
    ],
)
def test_extract_fixed_budget(text, amount):
    budget = extract_budget(text)
    assert budget.type == BudgetType.FIXED
    assert budget.min == budget.max == amount


def test_extract_budget_returns_none_without_money():
    assert extract_budget("Looking for a long term partner, budget negotiable") is None
