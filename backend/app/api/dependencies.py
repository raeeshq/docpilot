from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.database.repositories.vendors import VendorRepository
from app.database.session import SessionLocal
from app.pipeline.validation.validator import DocumentValidator
from app.services.documents import DocumentService


def get_db() -> Iterator[Session]:
    """Open a database session for one request and close it afterwards."""
    with SessionLocal() as session:
        yield session


DbSessionDep = Annotated[Session, Depends(get_db)]


def get_document_service(request: Request, db: DbSessionDep) -> DocumentService:
    """Return a document service built from the components created at startup."""
    return DocumentService(
        request.state.classifier,
        request.state.invoice_extractor,
        request.state.receipt_extractor,
        DocumentValidator(VendorRepository(db)),
    )


DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]
