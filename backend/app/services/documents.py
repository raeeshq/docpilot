import logging

from langfuse import get_client, observe
from langfuse.media import LangfuseMedia
from pydantic import BaseModel
from pydantic_ai import BinaryContent

from app.pipeline.classification.classifier import DocumentClassifier
from app.pipeline.classification.schemas import DocumentType
from app.pipeline.extraction.extractor import InvoiceExtractor, ReceiptExtractor
from app.pipeline.extraction.schemas import ExtractedInvoice, ExtractedReceipt
from app.pipeline.validation.schemas import ValidationResult
from app.pipeline.validation.validator import DocumentValidator

logger = logging.getLogger(__name__)


class PipelineResult(BaseModel):
    """Outcome of running a document through the pipeline."""

    document_type: DocumentType
    extraction: ExtractedInvoice | ExtractedReceipt | None = None
    validation: ValidationResult | None = None


class DocumentService:
    """Orchestrates the document pipeline: classification, extraction and validation."""

    def __init__(
        self,
        classifier: DocumentClassifier,
        invoice_extractor: InvoiceExtractor,
        receipt_extractor: ReceiptExtractor,
        validator: DocumentValidator,
    ) -> None:
        self._classifier = classifier
        self._invoice_extractor = invoice_extractor
        self._receipt_extractor = receipt_extractor
        self._validator = validator

    @observe(name="process-document", capture_input=False)
    def process(self, data: bytes, media_type: str) -> PipelineResult:
        """Classify the document, then extract and validate invoices and receipts.

        Each document is one Langfuse trace, with the file attached as its input.
        """
        langfuse = get_client()
        langfuse.update_current_span(
            input={
                "document": LangfuseMedia(content_bytes=data, content_type=media_type)
            }
        )
        document = BinaryContent(data=data, media_type=media_type)
        document_type = self._classifier.classify(document)
        langfuse.update_current_span(metadata={"document_type": document_type})
        logger.info("Document classified as %s", document_type)

        if document_type == DocumentType.INVOICE:
            extraction = self._invoice_extractor.extract(document)
        elif document_type == DocumentType.RECEIPT:
            extraction = self._receipt_extractor.extract(document)
        else:
            return PipelineResult(document_type=document_type)

        validation = self._validator.validate(extraction)
        return PipelineResult(
            document_type=document_type, extraction=extraction, validation=validation
        )
