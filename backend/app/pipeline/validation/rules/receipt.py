from datetime import date, timedelta
from decimal import Decimal

from app.pipeline.extraction.schemas import ExpenseCategory, ExtractedReceipt
from app.pipeline.validation.currency import to_usd
from app.pipeline.validation.schemas import Issue, IssueType

# Missing fields are already reported by check_empty_fields,
# so each rule below skips the fields it needs when they are empty.


def check_category_allowed(
    receipt: ExtractedReceipt, limits: dict[ExpenseCategory, Decimal]
) -> list[Issue]:
    """Flag receipts whose expense category is not on the reimbursable list."""
    if receipt.category is None or receipt.category in limits:
        return []
    return [
        Issue(
            type=IssueType.CATEGORY_NOT_ALLOWED,
            field="category",
            message=f"The {receipt.category} category is not reimbursable.",
        )
    ]


def check_category_limit(
    receipt: ExtractedReceipt, limits: dict[ExpenseCategory, Decimal]
) -> list[Issue]:
    """Flag receipts whose total, converted to USD, is above their category's cap."""
    if (
        receipt.category is None
        or receipt.total_amount is None
        or receipt.currency is None
        or receipt.category not in limits  # already reported by check_category_allowed
    ):
        return []
    category = receipt.category
    currency = receipt.currency.upper()
    total = receipt.total_amount
    total_usd = to_usd(total, currency)

    if total_usd is None:
        return [
            Issue(
                type=IssueType.UNSUPPORTED_CURRENCY,
                field="currency",
                message=f"{currency} cannot be converted to USD.",
            )
        ]
    limit = limits[category]
    if total_usd > limit:
        amount = f"{total:,.2f} {currency}"
        if currency != "USD":
            amount += f" ({total_usd:,.2f} USD)"
        return [
            Issue(
                type=IssueType.OVER_CATEGORY_LIMIT,
                field="total_amount",
                message=(
                    f"Total {amount} is above the {category} limit of {limit:,.2f} USD."
                ),
            )
        ]
    return []


def check_submission_window(
    receipt: ExtractedReceipt, window_days: int, today: date | None = None
) -> list[Issue]:
    """Flag receipts dated in the future or older than the submission window."""
    if receipt.receipt_date is None:
        return []
    today = today or date.today()
    receipt_date = receipt.receipt_date

    if receipt_date > today:
        return [
            Issue(
                type=IssueType.FUTURE_RECEIPT_DATE,
                field="receipt_date",
                message=f"Receipt date {receipt_date} is in the future.",
            )
        ]
    if receipt_date < today - timedelta(days=window_days):
        return [
            Issue(
                type=IssueType.OUTSIDE_SUBMISSION_WINDOW,
                field="receipt_date",
                message=(
                    f"Receipt date {receipt_date} is more than {window_days} days ago."
                ),
            )
        ]
    return []
