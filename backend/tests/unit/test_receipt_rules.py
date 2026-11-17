from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.pipeline.extraction.schemas import ExpenseCategory, ExtractedReceipt
from app.pipeline.validation.policy import ValidationPolicy
from app.pipeline.validation.rules.receipt import (
    check_category_allowed,
    check_category_limit,
    check_submission_window,
)
from app.pipeline.validation.schemas import IssueType

TODAY = date(2026, 1, 15)
WINDOW_DAYS = 90
LIMITS = ValidationPolicy().category_limits_usd  # meals: 100 USD


def issue_types(issues) -> list[IssueType]:
    return [issue.type for issue in issues]


# check_category_allowed


def test_reimbursable_category_passes(receipt: ExtractedReceipt) -> None:
    assert check_category_allowed(receipt, LIMITS) == []


def test_non_reimbursable_category_is_flagged(receipt: ExtractedReceipt) -> None:
    receipt = receipt.model_copy(update={"category": ExpenseCategory.OTHER})
    assert issue_types(check_category_allowed(receipt, LIMITS)) == [
        IssueType.CATEGORY_NOT_ALLOWED
    ]


# check_category_limit


@pytest.mark.parametrize(
    ("total", "currency"),
    [("100.00", "USD"), ("90.00", "EUR")],  # 90 EUR = 97.20 USD
)
def test_total_within_category_limit_passes(
    receipt: ExtractedReceipt, total: str, currency: str
) -> None:
    receipt = receipt.model_copy(
        update={"total_amount": Decimal(total), "currency": currency}
    )
    assert check_category_limit(receipt, LIMITS) == []


@pytest.mark.parametrize(
    ("total", "currency"),
    [("100.01", "USD"), ("95.00", "EUR")],  # 95 EUR = 102.60 USD
)
def test_total_over_category_limit_is_flagged(
    receipt: ExtractedReceipt, total: str, currency: str
) -> None:
    receipt = receipt.model_copy(
        update={"total_amount": Decimal(total), "currency": currency}
    )
    assert issue_types(check_category_limit(receipt, LIMITS)) == [
        IssueType.OVER_CATEGORY_LIMIT
    ]


def test_unsupported_currency_is_flagged(receipt: ExtractedReceipt) -> None:
    receipt = receipt.model_copy(update={"currency": "XYZ"})
    assert issue_types(check_category_limit(receipt, LIMITS)) == [
        IssueType.UNSUPPORTED_CURRENCY
    ]


def test_category_limit_skips_non_reimbursable_category(
    receipt: ExtractedReceipt,
) -> None:
    receipt = receipt.model_copy(
        update={"category": ExpenseCategory.OTHER, "total_amount": Decimal(10_000)}
    )
    assert check_category_limit(receipt, LIMITS) == []


# check_submission_window


@pytest.mark.parametrize("days_ago", [0, WINDOW_DAYS])
def test_receipt_inside_window_passes(receipt: ExtractedReceipt, days_ago: int) -> None:
    receipt = receipt.model_copy(
        update={"receipt_date": TODAY - timedelta(days=days_ago)}
    )
    assert check_submission_window(receipt, WINDOW_DAYS, today=TODAY) == []


def test_receipt_outside_window_is_flagged(receipt: ExtractedReceipt) -> None:
    receipt = receipt.model_copy(
        update={"receipt_date": TODAY - timedelta(days=WINDOW_DAYS + 1)}
    )
    assert issue_types(check_submission_window(receipt, WINDOW_DAYS, today=TODAY)) == [
        IssueType.OUTSIDE_SUBMISSION_WINDOW
    ]


def test_future_receipt_is_flagged(receipt: ExtractedReceipt) -> None:
    receipt = receipt.model_copy(update={"receipt_date": TODAY + timedelta(days=1)})
    assert issue_types(check_submission_window(receipt, WINDOW_DAYS, today=TODAY)) == [
        IssueType.FUTURE_RECEIPT_DATE
    ]
