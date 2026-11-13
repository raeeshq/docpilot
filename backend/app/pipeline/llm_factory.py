from pydantic_ai.models.openai import OpenAIResponsesModel
from pydantic_ai.providers.openai import OpenAIProvider

from app.core.config import settings


def llm_model(model: str) -> OpenAIResponsesModel:
    """Build an OpenAI model authenticated with the configured API key."""
    provider = OpenAIProvider(api_key=settings.openai.api_key.get_secret_value())
    return OpenAIResponsesModel(model, provider=provider)
