import pytest

from app.llm.usage import Usage, estimate_cost, estimate_tokens

PRICES = {"gemini/flash": [0.10, 0.40]}


def test_total_tokens():
    assert Usage(10, 5).total_tokens == 15


def test_estimate_tokens_scales_with_length():
    assert estimate_tokens("") == 0
    assert estimate_tokens("hi") == 1
    assert estimate_tokens("a" * 400) == 100


def test_cost_uses_input_and_output_prices_per_million():
    assert estimate_cost("gemini/flash", 1_000_000, 1_000_000, PRICES) == pytest.approx(0.5)
    assert estimate_cost("gemini/flash", 2000, 500, PRICES) == pytest.approx(0.0004)


def test_unknown_or_malformed_price_costs_nothing():
    assert estimate_cost("other/model", 1000, 1000, PRICES) == 0.0
    assert estimate_cost("m", 1000, 1000, {"m": [1.0]}) == 0.0
