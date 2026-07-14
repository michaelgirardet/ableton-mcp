"""Tests for Ollama connection error messages."""

from chat_cli.providers.ollama_errors import (
    OllamaConnectionError,
    format_ollama_connection_error,
    format_ollama_runtime_error,
)


def test_format_ollama_connection_error_includes_base_url() -> None:
    message = format_ollama_connection_error("http://localhost:11434")
    assert "localhost:11434" in message
    assert "tunnel SSH" in message
    assert "OLLAMA_BASE_URL" in message


def test_ollama_connection_error_is_runtime_error() -> None:
    err = OllamaConnectionError("http://localhost:11434")
    assert isinstance(err, RuntimeError)
    assert "localhost:11434" in str(err)


def test_format_ollama_runtime_error_input_stream() -> None:
    message = format_ollama_runtime_error("Error in input stream")
    assert "flux" in message.lower()
    assert "ollama" in message.lower()

