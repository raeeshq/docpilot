from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.pipeline.extraction.schemas import ExpenseCategory


class ValidationPolicy(BaseModel):
    """Business rules for automatic approval."""

    model_config = ConfigDict(frozen=True)

    # Highest invoice total approved automatically, per ISO 4217 currency code.
    approval_limits: dict[str, Decimal] = {"USD": Decimal(5000)}

    # Reimbursable receipt categories and the highest total allowed for each, in USD.
    # Any category not listed here is not reimbursable.
    category_limits_usd: dict[ExpenseCategory, Decimal] = {
        ExpenseCategory.TRAVEL: Decimal(1500),
        ExpenseCategory.LODGING: Decimal(500),
        ExpenseCategory.MEALS: Decimal(100),
        ExpenseCategory.OFFICE_SUPPLIES: Decimal(250),
        ExpenseCategory.TRAINING: Decimal(1000),
    }

    # Receipts older than this many days are outside the submission window.
    submission_window_days: int = 90
