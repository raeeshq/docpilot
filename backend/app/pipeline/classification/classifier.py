from pathlib import Path

from pydantic_ai import Agent, BinaryContent

from app.core.config import settings
from app.pipeline.classification.schemas import ClassifierOutput, DocumentType
from app.pipeline.llm_factory import llm_model

INSTRUCTIONS = Path(__file__).with_name("prompt.md").read_text(encoding="utf-8")


class DocumentClassifier:
    """Identifies the type of a document."""

    def __init__(self) -> None:
        self._agent = Agent(
            llm_model(settings.openai.classification_model),
            name="classify-document",
            output_type=ClassifierOutput,
            instructions=INSTRUCTIONS,
            model_settings={
                "thinking": settings.openai.classification_reasoning_effort
            },
            retries={"output": settings.openai.max_retries},
        )

    def classify(self, document: BinaryContent) -> DocumentType:
        result = self._agent.run_sync([document])
        return result.output.document_type
