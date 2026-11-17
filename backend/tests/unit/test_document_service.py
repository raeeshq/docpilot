import pytest
from pydantic import BaseModel
from pydantic_ai import BinaryContent

from app.pipeline.classification.schemas import DocumentType
from app.pipeline.extraction.schemas import ExtractedInvoice, ExtractedReceipt
from app.pipeline.validation.schemas import Decision
from app.pipeline.validation.validator import DocumentValidator
from app.services.documents import DocumentService

PDF = b"%PDF-1.4 test"


class FakeClassifier:
    def __init__(self, document_type: DocumentType) -> None:
        self.document_type = document_type

    def classify(self, document: BinaryContent) -> DocumentType:
        return self.document_type


class FakeExtractor:
    def __init__(self, result: BaseModel) -> None:
        self.result = result
        self.documents: list[BinaryContent] = []

    def extract(self, document: BinaryContent) -> BaseModel:
        self.documents.append(document)
        return self.result


@pytest.fixture
def extractors(invoice: ExtractedInvoice, receipt: ExtractedReceipt):
    return FakeExtractor(invoice), FakeExtractor(receipt)


def make_service(document_type, extractors, vendors) -> DocumentService:
    invoice_extractor, receipt_extractor = extractors
    return DocumentService(
        FakeClassifier(document_type),
        invoice_extractor,
        receipt_extractor,
        DocumentValidator(vendors),
    )


def test_invoice_is_extracted_and_validated(extractors, vendors, invoice) -> None:
    invoice_extractor, receipt_extractor = extractors
    service = make_service(DocumentType.INVOICE, extractors, vendors)

    result = service.process(PDF, "application/pdf")

    assert result.document_type == DocumentType.INVOICE
    assert result.extraction == invoice
    assert result.validation.decision == Decision.APPROVED
    assert invoice_extractor.documents[0].data == PDF
    assert receipt_extractor.documents == []


def test_receipt_is_extracted_and_validated(extractors, vendors, receipt) -> None:
    invoice_extractor, receipt_extractor = extractors
    service = make_service(DocumentType.RECEIPT, extractors, vendors)

    result = service.process(PDF, "image/png")

    assert result.document_type == DocumentType.RECEIPT
    assert result.extraction == receipt
    assert result.validation.decision == Decision.APPROVED
    assert receipt_extractor.documents[0].media_type == "image/png"
    assert invoice_extractor.documents == []


@pytest.mark.parametrize("document_type", [DocumentType.OTHER, DocumentType.UNREADABLE])
def test_unsupported_document_is_not_extracted(
    document_type, extractors, vendors
) -> None:
    invoice_extractor, receipt_extractor = extractors
    service = make_service(document_type, extractors, vendors)

    result = service.process(PDF, "application/pdf")

    assert result.document_type == document_type
    assert result.extraction is None
    assert result.validation is None
    assert invoice_extractor.documents == receipt_extractor.documents == []
