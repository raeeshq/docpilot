from enum import StrEnum

from pydantic import BaseModel


class DocumentType(StrEnum):
    INVOICE = "invoice"
    RECEIPT = "receipt"
    OTHER = "other"
    UNREADABLE = "unreadable"


class ClassifierOutput(BaseModel):
    """The type of a document."""

    document_type: DocumentType
