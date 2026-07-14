"""User-facing Ollama connection error messages."""

from __future__ import annotations

import httpx


def format_ollama_connection_error(base_url: str, exc: Exception | None = None) -> str:
    """Return actionable guidance when Ollama cannot be reached."""
    detail = f" ({exc})" if exc else ""
    return (
        f"Impossible de joindre Ollama à {base_url}{detail}.\n\n"
        "Vérifications :\n"
        "  1. Ollama distant — ouvrez d'abord le tunnel SSH (dans un terminal séparé) :\n"
        "     ssh -L 11434:127.0.0.1:11434 michael@192.168.1.24\n"
        "     (la machine distante doit être allumée et joignable sur le réseau)\n"
        "  2. Ollama local — lancez le service puis testez :\n"
        "     ollama serve\n"
        "     curl http://localhost:11434/api/tags\n"
        "  3. Vérifiez OLLAMA_BASE_URL et OLLAMA_MODEL dans .env\n"
        "  4. Vérifiez que le modèle est installé : ollama pull <modèle>"
    )


class OllamaConnectionError(RuntimeError):
    """Raised when the Ollama HTTP API is unreachable."""

    def __init__(self, base_url: str, cause: Exception | None = None) -> None:
        self.base_url = base_url
        self.cause = cause
        super().__init__(format_ollama_connection_error(base_url, cause))


def raise_if_connection_error(base_url: str, exc: Exception) -> None:
    """Re-raise httpx connection errors as OllamaConnectionError."""
    if isinstance(exc, httpx.ConnectError):
        raise OllamaConnectionError(base_url, exc) from exc
    if isinstance(exc, httpx.TimeoutException):
        raise OllamaConnectionError(
            base_url,
            exc,
        ) from exc


def format_ollama_runtime_error(message: str) -> str:
    """Map raw Ollama/model errors to actionable French messages."""
    text = (message or "").strip()
    lower = text.lower()
    if "error in input stream" in lower:
        return (
            "Erreur Ollama : le flux a été interrompu (timeout, crash du modèle "
            "ou connexion instable). Réessayez, augmentez REQUEST_TIMEOUT_SECONDS, "
            "ou choisissez un modèle plus léger."
        )
    if "model" in lower and "not found" in lower:
        return (
            f"{text}\n\nInstallez le modèle avec : ollama pull <nom>"
        )
    if isinstance(message, OllamaConnectionError):
        return str(message)
    return text
