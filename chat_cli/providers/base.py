"""Abstract LLM provider interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolDefinition:
    """Tool schema exposed to the LLM."""

    name: str
    description: str
    parameters: dict[str, Any]


@dataclass
class ToolCall:
    """A tool invocation requested by the LLM."""

    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class ChatMessage:
    """Provider-agnostic chat message."""

    role: str
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    tool_name: str | None = None


@dataclass
class ChatResponse:
    """Normalized response from an LLM provider."""

    message: ChatMessage
    raw: dict[str, Any] = field(default_factory=dict)


class LLMProvider(ABC):
    """Base class for LLM backends (Ollama, Gemini, OpenAI, ...)."""

    @abstractmethod
    async def chat(
        self,
        messages: list[ChatMessage],
        tools: list[ToolDefinition],
    ) -> ChatResponse:
        """Send messages and optional tools, returning the assistant reply."""
