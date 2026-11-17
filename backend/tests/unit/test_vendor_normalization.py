import pytest

from app.database.repositories.vendors import normalize_vendor_name


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("acme", "acme"),
        ("Acme LLC", "acme"),
        ("The ACME, Inc.", "acme"),
        ("Café", "cafe"),
        ("ＡＣＭＥ", "acme"),
        ("Straße", "strasse"),
        ("Smith & Sons", "smith and sons"),
        ("Acme L.L.C.", "acme"),
        ("McDonald's", "mcdonalds"),
        ("Acme-Widgets", "acme widgets"),
        ("Acme Holdings Co Ltd", "acme holdings"),
        ("Johnson & Co", "johnson"),
        ("The", "the"),
        ("  Acme   GmbH  ", "acme"),
    ],
)
def test_normalize_vendor_name(name: str, expected: str) -> None:
    assert normalize_vendor_name(name) == expected
