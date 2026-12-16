class UnknownCurrency(ValueError):
    """There is no PKR rate configured for this currency."""


def to_pkr(amount: float, currency: str, rates: dict[str, float]) -> float:
    """Convert with the configured rates, so old earnings move when you update a rate."""
    rate = rates.get(currency.upper())
    if rate is None:
        raise UnknownCurrency(f"no PKR rate for {currency}; add it to PKR_RATES")
    return round(amount * rate, 2)
