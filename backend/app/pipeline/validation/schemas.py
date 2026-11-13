from enum import StrEnum

from pydantic import BaseModel, Field


class Decision(StrEnum):
    APPROVED = "approved"
    NEEDS_REVIEW = "needs_review"


class IssueType(StrEnum):
    MISSING_FIELD = "missing_field"
    UNREADABLE_FIELD = "unreadable_field"
    UNKNOWN_VENDOR = "unknown_vendor"
    DUE_DATE_BEFORE_INVOICE_DATE = "due_date_before_invoice_date"
    PAST_DUE = "past_due"
    OVER_APPROVAL_LIMIT = "over_approval_limit"
    NO_APPROVAL_LIMIT = "no_approval_limit"
    CATEGORY_NOT_ALLOWED = "category_not_allowed"
    FUTURE_RECEIPT_DATE = "future_receipt_date"
    OUTSIDE_SUBMISSION_WINDOW = "outside_submission_window"
    OVER_CATEGORY_LIMIT = "over_category_limit"
    UNSUPPORTED_CURRENCY = "unsupported_currency"


class Issue(BaseModel):
    """A problem found in the extracted fields."""

    type: IssueType
    field: str
    message: str


class ValidationResult(BaseModel):
    """Whether a document is approved, and why not if it needs review."""

    decision: Decision
    issues: list[Issue] = Field(default_factory=list)
