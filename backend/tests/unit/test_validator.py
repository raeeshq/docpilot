from decimal import Decimal

from app.pipeline.extraction.schemas import (
    ExpenseCategory,
    ExtractedInvoice,
    ExtractedReceipt,
)
from app.pipeline.validation.policy import ValidationPolicy
from app.pipeline.validation.schemas import Decision, IssueType
from app.pipeline.validation.validator import DocumentValidator


def test_clean_invoice_is_approved(invoice: ExtractedInvoice, vendors) -> None:
    result = DocumentValidator(vendors).validate(invoice)

    assert result.decision == Decision.APPROVED
    assert result.issues == []


def test_clean_receipt_is_approved(receipt: ExtractedReceipt, vendors) -> None:
    result = DocumentValidator(vendors).validate(receipt)

    assert result.decision == Decision.APPROVED
    assert result.issues == []


def test_invoice_with_issues_needs_review(invoice: ExtractedInvoice, vendors) -> None:
    invoice = invoice.model_copy(update={"vendor_name": "Globex", "currency": None})

    result = DocumentValidator(vendors).validate(invoice)

    assert result.decision == Decision.NEEDS_REVIEW
    assert [issue.type for issue in result.issues] == [
        IssueType.MISSING_FIELD,
        IssueType.UNKNOWN_VENDOR,
    ]


def test_receipt_with_issues_needs_review(receipt: ExtractedReceipt, vendors) -> None:
    receipt = receipt.model_copy(update={"category": ExpenseCategory.OTHER})

    result = DocumentValidator(vendors).validate(receipt)

    assert result.decision == Decision.NEEDS_REVIEW
    assert [issue.type for issue in result.issues] == [IssueType.CATEGORY_NOT_ALLOWED]


def test_custom_policy_is_applied(invoice: ExtractedInvoice, vendors) -> None:
    policy = ValidationPolicy(approval_limits={"USD": Decimal(500)})

    result = DocumentValidator(vendors, policy).validate(invoice)

    assert result.decision == Decision.NEEDS_REVIEW
    assert [issue.type for issue in result.issues] == [IssueType.OVER_APPROVAL_LIMIT]
