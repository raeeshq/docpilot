from functools import partial

from langfuse import observe

from app.database.repositories.vendors import VendorRepository
from app.pipeline.extraction.schemas import ExtractedInvoice, ExtractedReceipt
from app.pipeline.validation.policy import ValidationPolicy
from app.pipeline.validation.rules.common import check_empty_fields
from app.pipeline.validation.rules.invoice import (
    check_approval_threshold,
    check_due_date,
    check_known_vendor,
)
from app.pipeline.validation.rules.receipt import (
    check_category_allowed,
    check_category_limit,
    check_submission_window,
)
from app.pipeline.validation.schemas import Decision, Issue, ValidationResult


class DocumentValidator:
    """Runs the rules for the document's type and decides whether to approve it."""

    def __init__(
        self, vendors: VendorRepository, policy: ValidationPolicy | None = None
    ) -> None:
        policy = policy or ValidationPolicy()
        self._invoice_rules = [
            check_empty_fields,
            partial(check_known_vendor, vendors=vendors),
            check_due_date,
            partial(check_approval_threshold, limits=policy.approval_limits),
        ]
        self._receipt_rules = [
            check_empty_fields,
            partial(check_category_allowed, limits=policy.category_limits_usd),
            partial(check_category_limit, limits=policy.category_limits_usd),
            partial(check_submission_window, window_days=policy.submission_window_days),
        ]

    @observe(name="validate-document")
    def validate(
        self, extraction: ExtractedInvoice | ExtractedReceipt
    ) -> ValidationResult:
        if isinstance(extraction, ExtractedInvoice):
            rules = self._invoice_rules
        else:
            rules = self._receipt_rules

        issues: list[Issue] = []
        for rule in rules:
            issues.extend(rule(extraction))

        decision = Decision.NEEDS_REVIEW if issues else Decision.APPROVED
        return ValidationResult(decision=decision, issues=issues)
