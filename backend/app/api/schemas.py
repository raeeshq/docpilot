from app.services.documents import PipelineResult


class DocumentResponse(PipelineResult):
    """Result of processing an uploaded document, plus a message for the user."""

    message: str | None = None
