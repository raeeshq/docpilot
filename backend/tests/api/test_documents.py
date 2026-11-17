import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user_id
from app.api.routes import documents
from app.main import app
from app.pipeline.classification.schemas import DocumentType
from app.pipeline.validation.schemas import Decision, ValidationResult
from app.services.documents import PipelineResult

PDF = b"%PDF-1.4 test"


def upload(client: TestClient, data: bytes = PDF, media_type="application/pdf"):
    return client.post("/documents", files={"file": ("doc", data, media_type)})


def test_processes_supported_document(client, document_service, invoice) -> None:
    document_service.result = PipelineResult(
        document_type=DocumentType.INVOICE,
        extraction=invoice,
        validation=ValidationResult(decision=Decision.APPROVED),
    )

    response = upload(client)

    assert response.status_code == 200
    body = response.json()
    assert body["document_type"] == "invoice"
    assert body["extraction"]["vendor_name"] == invoice.vendor_name
    assert body["validation"] == {"decision": "approved", "issues": []}
    assert body["message"] is None
    assert document_service.calls == [(PDF, "application/pdf")]


@pytest.mark.parametrize("document_type", [DocumentType.OTHER, DocumentType.UNREADABLE])
def test_unsupported_document_gets_a_message(
    client, document_service, document_type
) -> None:
    document_service.result = PipelineResult(document_type=document_type)

    response = upload(client)

    assert response.status_code == 200
    assert response.json() == {
        "document_type": document_type,
        "extraction": None,
        "validation": None,
        "message": documents.MESSAGES[document_type],
    }


def test_rejects_unsupported_file_type(client, document_service) -> None:
    response = upload(client, b"hello", "text/plain")

    assert response.status_code == 415
    assert document_service.calls == []


def test_rejects_file_over_size_limit(
    client, document_service, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(documents, "MAX_FILE_SIZE", 4)

    response = upload(client, b"12345")

    assert response.status_code == 413
    assert document_service.calls == []


def test_requires_a_file(client, document_service) -> None:
    response = client.post("/documents")

    assert response.status_code == 422
    assert document_service.calls == []


def test_requires_a_token(client, document_service) -> None:
    del app.dependency_overrides[get_current_user_id]

    response = upload(client)

    assert response.status_code == 401
    assert document_service.calls == []


def test_rejects_an_invalid_token(client, document_service) -> None:
    del app.dependency_overrides[get_current_user_id]

    response = client.post(
        "/documents",
        files={"file": ("doc", PDF, "application/pdf")},
        headers={"Authorization": "Bearer not-a-jwt"},
    )

    assert response.status_code == 401
    assert document_service.calls == []
