import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client

from app.api.routes import documents, health
from app.core.config import settings
from app.core.observability import observability
from app.database.session import engine
from app.pipeline.classification.classifier import DocumentClassifier
from app.pipeline.extraction.extractor import InvoiceExtractor, ReceiptExtractor

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
# httpx logs every outbound request (OpenAI, Langfuse) at INFO; keep only its warnings.
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Set up shared resources on startup and clean them up on shutdown."""
    with observability():
        state = {
            "classifier": DocumentClassifier(),
            "invoice_extractor": InvoiceExtractor(),
            "receipt_extractor": ReceiptExtractor(),
            "supabase": create_client(
                settings.supabase.url, settings.supabase.publishable_key
            ),
        }
        logger.info("Startup complete (environment=%s)", settings.environment)
        try:
            yield state
        finally:
            engine.dispose()


app = FastAPI(
    lifespan=lifespan,
    openapi_url="/openapi.json" if settings.environment == "development" else None,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors.origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(health.router)
app.include_router(documents.router)
