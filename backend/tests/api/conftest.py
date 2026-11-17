import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user_id, get_document_service
from app.main import app
from app.pipeline.classification.schemas import DocumentType
from app.services.documents import PipelineResult

USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


class StubDocumentService:
    """Returns a preset result instead of running the pipeline."""

    def __init__(self) -> None:
        self.result = PipelineResult(document_type=DocumentType.OTHER)
        self.calls: list[tuple[bytes, str]] = []

    def process(self, data: bytes, media_type: str) -> PipelineResult:
        self.calls.append((data, media_type))
        return self.result


@pytest.fixture
def document_service() -> StubDocumentService:
    return StubDocumentService()


@pytest.fixture
def client(document_service: StubDocumentService) -> Iterator[TestClient]:
    """A client that runs the app's lifespan, logged in, with the pipeline stubbed out."""
    app.dependency_overrides[get_current_user_id] = lambda: USER_ID
    app.dependency_overrides[get_document_service] = lambda: document_service
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
