from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

InvoiceField = Literal[
    "vendor_name",
    "invoice_number",
    "invoice_date",
    "due_date",
    "total_amount",
    "currency",
]
ReceiptField = Literal[
    "merchant_name", "receipt_date", "total_amount", "currency", "category"
]


class ExpenseCategory(StrEnum):
    TRAVEL = "travel"  # flights, taxis, trains, fuel, parking
    LODGING = "lodging"  # hotels
    MEALS = "meals"  # restaurants, coffee, food
    OFFICE_SUPPLIES = "office_supplies"  # stationery, small equipment, software
    TRAINING = "training"  # courses, conferences, books
    OTHER = "other"  # personal purchases and anything that doesn't fit


class ExtractedInvoice(BaseModel):
    """Fields extracted from an invoice."""

    vendor_name: str | None = None
    invoice_number: str | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    total_amount: Decimal | None = Field(
        default=None, description="Final amount due, including tax."
    )
    currency: str | None = Field(default=None, description="ISO 4217 code, e.g. USD.")
    unreadable_fields: list[InvoiceField] = Field(
        default_factory=list,
        description="Names of fields that appear on the document but are too unclear to read.",
    )


class ExtractedReceipt(BaseModel):
    """Fields extracted from a receipt."""

    merchant_name: str | None = None
    receipt_date: date | None = None
    total_amount: Decimal | None = Field(
        default=None, description="Final amount paid, including tax and tip."
    )
    currency: str | None = Field(default=None, description="ISO 4217 code, e.g. USD.")
    category: ExpenseCategory | None = Field(
        default=None, description="Expense category inferred from what was purchased."
    )
    unreadable_fields: list[ReceiptField] = Field(
        default_factory=list,
        description="Names of fields that appear on the document but are too unclear to read.",
    )
