from pathlib import Path
from typing import Literal

from pydantic import BaseModel, SecretStr
from pydantic_ai.settings import ThinkingLevel
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class DatabaseSettings(BaseModel):
    """Postgres connection settings."""

    url: SecretStr


class SupabaseSettings(BaseModel):
    """Supabase project URL and publishable key."""

    url: str
    publishable_key: str


class OpenAISettings(BaseModel):
    """OpenAI API settings."""

    api_key: SecretStr
    classification_model: str = "gpt-5.4-mini"
    extraction_model: str = "gpt-6.1-terra"
    classification_reasoning_effort: ThinkingLevel = False
    extraction_reasoning_effort: ThinkingLevel = False
    max_retries: int = 2


class LangfuseSettings(BaseModel):
    """Langfuse project keys and the URL that traces are sent to."""

    public_key: str
    secret_key: SecretStr
    base_url: str


class CORSSettings(BaseModel):
    """Browser origins allowed to call the API. Never include "*"."""

    origins: list[str] = ["http://localhost:5173"]


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        env_nested_delimiter="_",
        env_nested_max_split=1,
        extra="ignore",
    )

    # The API docs (/docs, /redoc, /openapi.json) are only served in development.
    environment: Literal["development", "production"] = "production"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database: DatabaseSettings
    supabase: SupabaseSettings
    openai: OpenAISettings
    langfuse: LangfuseSettings
    cors: CORSSettings = CORSSettings()


settings = Settings()
