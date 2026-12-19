"""Provider factory."""

from chat_cli.config import Settings
from chat_cli.providers.base import LLMProvider
from chat_cli.providers.ollama import OllamaProvider


def get_provider(settings: Settings) -> LLMProvider:
    """Return the configured LLM provider implementation."""
    provider = settings.llm_provider.lower().strip()
    if provider == "ollama":
        return OllamaProvider(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            timeout_seconds=settings.request_timeout_seconds,
            temperature=settings.ollama_temperature,
        )
    raise ValueError(
        f"Unsupported LLM provider '{settings.llm_provider}'. "
        "Supported providers: ollama"
    )
