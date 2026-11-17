from fastapi import APIRouter, Depends, HTTPException, UploadFile, status

from app.api.dependencies import DocumentServiceDep, get_current_user_id
from app.api.schemas import DocumentResponse
from app.pipeline.classification.schemas import DocumentType

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
SUPPORTED_MEDIA_TYPES = {"application/pdf", "image/png", "image/jpeg"}
MESSAGES = {
    DocumentType.UNREADABLE: "Document is unreadable. Please upload a clearer copy.",
    DocumentType.OTHER: "Only invoices and receipts are supported.",
}

# Every document route requires a signed-in user.
router = APIRouter(
    prefix="/documents",
    tags=["documents"],
    dependencies=[Depends(get_current_user_id)],
)


@router.post("")
def process_document(file: UploadFile, service: DocumentServiceDep) -> DocumentResponse:
    """Upload a document and run it through the pipeline."""
    data, media_type = _validate_upload(file)
    result = service.process(data, media_type)
    return DocumentResponse(**dict(result), message=MESSAGES.get(result.document_type))


def _validate_upload(file: UploadFile) -> tuple[bytes, str]:
    """Return the file's bytes and media type; reject bad types and big files."""
    media_type = file.content_type or ""
    if media_type not in SUPPORTED_MEDIA_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file type. Please upload a PDF, PNG or JPEG.",
        )
    data = file.file.read(MAX_FILE_SIZE + 1)
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="File is too large. The maximum size is 10 MB.",
        )
    return data, media_type
