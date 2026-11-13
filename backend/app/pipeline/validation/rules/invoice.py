from datetime import date
from decimal import Decimal

from app.database.repositories.vendors import VendorRepository
from app.pipeline.extraction.schemas import ExtractedInvoice
from app.pipeline.validation.schemas import Issue, IssueType

# Missing fields are already reported by check_empty_fields,
# so each rule below skips the fields it needs when they are empty.


def check_known_vendor(
    invoice: ExtractedInvoice, vendors: VendorRepository
) -> list[Issue]:
    """Flag invoices whose vendor is not on the approved vendor list."""
    if invoice.vendor_name is None or vendors.exists(invoice.vendor_name):
        return []
    return [
        Issue(
            type=IssueType.UNKNOWN_VENDOR,
            field="vendor_name",
            message=f"{invoice.vendor_name} is not an approved vendor.",
        )
    ]


def check_due_date(invoice: ExtractedInvoice, today: date | None = None) -> list[Issue]:
    """Flag invoices whose due date is before the invoice date or has already passed."""
    if invoice.due_date is None:
        return []
    today = today or date.today()
    due_date = invoice.due_date
    invoice_date = invoice.invoice_date

    issues = []
    if invoice_date is not None and due_date < invoice_date:
        issues.append(
            Issue(
                type=IssueType.DUE_DATE_BEFORE_INVOICE_DATE,
                field="due_date",
                message=f"Due date {due_date} is before the invoice date {invoice_date}.",
            )
        )
    if due_date < today:
        issues.append(
            Issue(
                type=IssueType.PAST_DUE,
                field="due_date",
                message=f"Due date {due_date} has already passed.",
            )
        )
    return issues


def check_approval_threshold(
    invoice: ExtractedInvoice, limits: dict[str, Decimal]
) -> list[Issue]:
    """Flag invoices above the auto-approval limit for their currency."""
    if invoice.total_amount is None or invoice.currency is None:
        return []
    currency = invoice.currency.upper()
    limit = limits.get(currency)

    if limit is None:
        return [
            Issue(
                type=IssueType.NO_APPROVAL_LIMIT,
                field="currency",
                message=f"No auto-approval limit is set for {currency}.",
            )
        ]
    if invoice.total_amount > limit:
        return [
            Issue(
                type=IssueType.OVER_APPROVAL_LIMIT,
                field="total_amount",
                message=(
                    f"Total {invoice.total_amount:,.2f} {currency} is above "
                    f"the auto-approval limit of {limit:,.2f} {currency}."
                ),
            )
        ]
    return []
