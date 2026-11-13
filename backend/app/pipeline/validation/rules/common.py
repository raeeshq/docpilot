from app.pipeline.extraction.schemas import ExtractedInvoice, ExtractedReceipt
from app.pipeline.validation.schemas import Issue, IssueType


def check_empty_fields(
    extraction: ExtractedInvoice | ExtractedReceipt,
) -> list[Issue]:
    """Flag fields that are empty, saying whether they are missing or unreadable."""
    issues = []
    for field in type(extraction).model_fields:
        if field == "unreadable_fields" or getattr(extraction, field) is not None:
            continue
        label = field.replace("_", " ").capitalize()
        if field in extraction.unreadable_fields:
            issue_type = IssueType.UNREADABLE_FIELD
            message = f"{label} is present but unclear."
        else:
            issue_type = IssueType.MISSING_FIELD
            message = f"{label} is missing."
        issues.append(Issue(type=issue_type, field=field, message=message))
    return issues
