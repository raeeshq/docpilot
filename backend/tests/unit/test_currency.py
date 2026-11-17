from decimal import Decimal

import pytest

from app.pipeline.validation.currency import to_usd


@pytest.mark.parametrize(
    ("amount", "currency", "expected"),
    [
        ("100", "USD", "100.00"),
        ("100", "EUR", "108.00"),
        ("100", "eur", "108.00"),
        ("10.005", "USD", "10.01"),  # exactly halfway rounds up to 2 decimals
    ],
)
def test_to_usd_converts_and_rounds(amount: str, currency: str, expected: str) -> None:
    assert to_usd(Decimal(amount), currency) == Decimal(expected)


def test_to_usd_returns_none_for_unsupported_currency() -> None:
    assert to_usd(Decimal(100), "XYZ") is None
