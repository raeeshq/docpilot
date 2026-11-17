from datetime import date
from decimal import Decimal

from app.pipeline.extraction.schemas import ExtractedInvoice
from app.pipeline.validation.rules.common import check_empty_fields
from app.pipeline.validation.rules.invoice import (
    check_approval_threshold,
    check_due_date,
    check_known_vendor,
)
from app.pipeline.validation.schemas import IssueType

TODAY = date(2026, 1, 15)
LIMITS = {"USD": Decimal(5000)}


def issue_types(issues) -> list[IssueType]:
    return [issue.type for issue in issues]


# check_empty_fields


def test_complete_invoice_has_no_empty_fields(invoice: ExtractedInvoice) -> None:
    assert check_empty_fields(invoice) == []


def test_empty_fields_are_reported_as_missing_or_unreadable(
    invoice: ExtractedInvoice,
) -> None:
    invoice = invoice.model_copy(
        update={
            "invoice_number": None,
            "currency": None,
            "unreadable_fields": ["currency"],
        }
    )

    issues = {issue.field: issue.type for issue in check_empty_fields(invoice)}

    assert issues == {
        "invoice_number": IssueType.MISSING_FIELD,
        "currency": IssueType.UNREADABLE_FIELD,
    }


# check_known_vendor


def test_known_vendor_matches_name_variants(invoice: ExtractedInvoice, vendors) -> None:
    invoice = invoice.model_copy(update={"vendor_name": "The ACME LLC"})
    assert check_known_vendor(invoice, vendors) == []


def test_unknown_vendor_is_flagged(invoice: ExtractedInvoice, vendors) -> None:
    invoice = invoice.model_copy(update={"vendor_name": "Globex"})
    assert issue_types(check_known_vendor(invoice, vendors)) == [
        IssueType.UNKNOWN_VENDOR
    ]


def test_missing_vendor_is_skipped(invoice: ExtractedInvoice, vendors) -> None:
    invoice = invoice.model_copy(update={"vendor_name": None})
    assert check_known_vendor(invoice, vendors) == []


# check_due_date


def test_valid_due_date_passes(invoice: ExtractedInvoice) -> None:
    invoice = invoice.model_copy(
        update={"invoice_date": date(2026, 1, 10), "due_date": date(2026, 2, 10)}
    )
    assert check_due_date(invoice, today=TODAY) == []


def test_due_date_before_invoice_date_is_flagged(invoice: ExtractedInvoice) -> None:
    invoice = invoice.model_copy(
        update={"invoice_date": date(2026, 2, 1), "due_date": date(2026, 1, 20)}
    )
    assert issue_types(check_due_date(invoice, today=TODAY)) == [
        IssueType.DUE_DATE_BEFORE_INVOICE_DATE
    ]


def test_past_due_date_is_flagged(invoice: ExtractedInvoice) -> None:
    invoice = invoice.model_copy(
        update={"invoice_date": date(2026, 1, 1), "due_date": date(2026, 1, 14)}
    )
    assert issue_types(check_due_date(invoice, today=TODAY)) == [IssueType.PAST_DUE]


def test_due_date_can_fail_both_checks(invoice: ExtractedInvoice) -> None:
    invoice = invoice.model_copy(
        update={"invoice_date": date(2026, 1, 10), "due_date": date(2026, 1, 5)}
    )
    assert issue_types(check_due_date(invoice, today=TODAY)) == [
        IssueType.DUE_DATE_BEFORE_INVOICE_DATE,
        IssueType.PAST_DUE,
    ]


# check_approval_threshold


def test_total_at_limit_passes(invoice: ExtractedInvoice) -> None:
    invoice = invoice.model_copy(update={"total_amount": Decimal(5000)})
    assert check_approval_threshold(invoice, LIMITS) == []


def test_total_over_limit_is_flagged(invoice: ExtractedInvoice) -> None:
    invoice = invoice.model_copy(update={"total_amount": Decimal("5000.01")})
    assert issue_types(check_approval_threshold(invoice, LIMITS)) == [
        IssueType.OVER_APPROVAL_LIMIT
    ]


def test_currency_without_limit_is_flagged(invoice: ExtractedInvoice) -> None:
    invoice = invoice.model_copy(update={"currency": "eur"})
    assert issue_types(check_approval_threshold(invoice, LIMITS)) == [
        IssueType.NO_APPROVAL_LIMIT
    ]
