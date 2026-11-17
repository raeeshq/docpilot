"""Shared test setup.

`app.core.config` builds its settings at import time, so dummy values are set here
before anything imports `app`. Real environment variables and `.env` entries are
overridden, so tests never touch a real database, Supabase, OpenAI or Langfuse.
"""

import os

os.environ.update(
    {
        "ENVIRONMENT": "development",
        "DATABASE_URL": "postgresql+psycopg://test:test@localhost:5432/test",
        "SUPABASE_URL": "http://localhost",
        "SUPABASE_PUBLISHABLE_KEY": "test",
        "OPENAI_API_KEY": "test",
        "LANGFUSE_PUBLIC_KEY": "test",
        "LANGFUSE_SECRET_KEY": "test",
        "LANGFUSE_BASE_URL": "http://localhost",
        "LANGFUSE_TRACING_ENABLED": "false",
    }
)

from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.database.repositories.vendors import normalize_vendor_name
from app.pipeline.extraction.schemas import (
    ExpenseCategory,
    ExtractedInvoice,
    ExtractedReceipt,
)


class FakeVendorRepository:
    """In-memory stand-in for VendorRepository."""

    def __init__(self, *names: str) -> None:
        self._names = {normalize_vendor_name(name) for name in names}

    def exists(self, name: str) -> bool:
        return normalize_vendor_name(name) in self._names


@pytest.fixture
def vendors() -> FakeVendorRepository:
    return FakeVendorRepository("Acme, Inc.")


@pytest.fixture
def invoice() -> ExtractedInvoice:
    """An invoice that passes every rule."""
    today = date.today()
    return ExtractedInvoice(
        vendor_name="Acme Inc",
        invoice_number="INV-001",
        invoice_date=today,
        due_date=today + timedelta(days=30),
        total_amount=Decimal("1000.00"),
        currency="USD",
    )


@pytest.fixture
def receipt() -> ExtractedReceipt:
    """A receipt that passes every rule."""
    return ExtractedReceipt(
        merchant_name="Corner Cafe",
        receipt_date=date.today(),
        total_amount=Decimal("25.00"),
        currency="USD",
        category=ExpenseCategory.MEALS,
    )
