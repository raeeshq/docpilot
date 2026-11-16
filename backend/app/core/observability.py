from collections.abc import Iterator
from contextlib import contextmanager

from langfuse import Langfuse
from pydantic_ai import Agent, InstrumentationSettings

from app.core.config import settings


@contextmanager
def observability() -> Iterator[None]:
    """Send traces to Langfuse while the app runs, and flush them on shutdown.

    The Langfuse client must be created before instrumenting the agents: it
    registers the OpenTelemetry tracer provider that Pydantic AI uses.

    Binary content is left out of agent spans so each upload isn't copied into
    every span; the document is attached once to the root span instead.
    """
    langfuse = Langfuse(
        public_key=settings.langfuse.public_key,
        secret_key=settings.langfuse.secret_key.get_secret_value(),
        base_url=settings.langfuse.base_url,
        environment=settings.environment,
    )
    Agent.instrument_all(InstrumentationSettings(include_binary_content=False))
    try:
        yield
    finally:
        langfuse.shutdown()
