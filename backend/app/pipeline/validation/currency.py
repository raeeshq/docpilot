from decimal import ROUND_HALF_UP, Decimal

# USD value of one unit of each supported ISO 4217 currency.
# A fixed snapshot so validation is deterministic; swap for a live rate source if needed.
USD_RATES: dict[str, Decimal] = {
    "USD": Decimal(1),
    "EUR": Decimal("1.08"),
    "GBP": Decimal("1.27"),
    "INR": Decimal("0.012"),
    "AED": Decimal("0.2723"),
    "CAD": Decimal("0.73"),
    "AUD": Decimal("0.66"),
    "SGD": Decimal("0.75"),
    "JPY": Decimal("0.0067"),
}

CENTS = Decimal("0.01")


def to_usd(amount: Decimal, currency: str) -> Decimal | None:
    """Convert an amount to USD, rounded to cents, or None if the currency is unsupported."""
    rate = USD_RATES.get(currency.upper())
    if rate is None:
        return None
    return (amount * rate).quantize(CENTS, rounding=ROUND_HALF_UP)
