from pathlib import Path

from pydantic_ai import Agent, BinaryContent

from app.core.config import settings
from app.pipeline.extraction.schemas import ExtractedInvoice, ExtractedReceipt
from app.pipeline.llm_factory import llm_model

INSTRUCTIONS = Path(__file__).with_name("prompt.md").read_text(encoding="utf-8")


class InvoiceExtractor:
    """Extracts structured fields from an invoice."""

    def __init__(self) -> None:
        self._agent = Agent(
            llm_model(settings.openai.extraction_model),
            name="extract-invoice",
            output_type=ExtractedInvoice,
            instructions=INSTRUCTIONS,
            model_settings={"thinking": settings.openai.extraction_reasoning_effort},
            retries={"output": settings.openai.max_retries},
        )

    def extract(self, document: BinaryContent) -> ExtractedInvoice:
        result = self._agent.run_sync([document])
        return result.output


class ReceiptExtractor:
    """Extracts structured fields from a receipt."""

    def __init__(self) -> None:
        self._agent = Agent(
            llm_model(settings.openai.extraction_model),
            name="extract-receipt",
            output_type=ExtractedReceipt,
            instructions=INSTRUCTIONS,
            model_settings={"thinking": settings.openai.extraction_reasoning_effort},
            retries={"output": settings.openai.max_retries},
        )

    def extract(self, document: BinaryContent) -> ExtractedReceipt:
        result = self._agent.run_sync([document])
        return result.output
