import uuid
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWTError
from sqlalchemy.orm import Session
from supabase import AuthError, Client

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


def get_current_user_id(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
) -> uuid.UUID:
    """Return the logged-in user's id from their Supabase token, or raise 401 if the token is invalid.

    The token is checked using Supabase's public keys, which are cached so most requests don't need a network call.
    """
    supabase: Client = request.state.supabase
    try:
        response = supabase.auth.get_claims(jwt=credentials.credentials)
        user_id = uuid.UUID(response["claims"]["sub"])
    except (AuthError, ValueError, KeyError, PyJWTError):
        user_id = None
    if user_id is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_id


CurrentUserId = Annotated[uuid.UUID, Depends(get_current_user_id)]
