import pytest

from app.analytics.money import UnknownCurrency, to_pkr
from app.config import Settings

RATES = {"PKR": 1.0, "USD": 280.0}


def test_converts_with_the_given_rate():
    assert to_pkr(100, "USD", RATES) == 28000
    assert to_pkr(5000, "PKR", RATES) == 5000


def test_currency_case_does_not_matter():
    assert to_pkr(1, "usd", RATES) == 280


def test_missing_rate_is_an_error_not_a_zero():
    with pytest.raises(UnknownCurrency, match="CAD"):
        to_pkr(10, "CAD", RATES)


def test_rates_can_be_set_from_the_environment(monkeypatch):
    monkeypatch.setenv("PKR_RATES", '{"USD": 300}')
    assert to_pkr(2, "USD", Settings(_env_file=None).pkr_rates) == 600
