"""Ollama LLM provider with native tool calling support."""

import json
import logging
import uuid
from typing import Any

import httpx

from chat_cli.providers.base import (
    ChatMessage,
    ChatResponse,
    LLMProvider,
    ToolCall,
    ToolDefinition,
)

logger = logging.getLogger(__name__)


class OllamaProvider(LLMProvider):
    """Chat backend using Ollama's /api/chat endpoint."""

    def __init__(
        self,
        base_url: str,
        model: str,
        timeout_seconds: float = 120.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout_seconds

    async def chat(
        self,
        messages: list[ChatMessage],
        tools: list[ToolDefinition],
    ) -> ChatResponse:
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [_serialize_message(message) for message in messages],
            "stream": False,
        }
        if tools:
            payload["tools"] = [_serialize_tool(tool) for tool in tools]

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(f"{self._base_url}/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()

        message_data = data.get("message", {})
        tool_calls = _parse_tool_calls(message_data.get("tool_calls", []))
        assistant = ChatMessage(
            role="assistant",
            content=message_data.get("content", "") or "",
            tool_calls=tool_calls,
        )
        return ChatResponse(message=assistant, raw=data)


def _serialize_tool(tool: ToolDefinition) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters,
        },
    }


def _serialize_message(message: ChatMessage) -> dict[str, Any]:
    payload: dict[str, Any] = {"role": message.role}
    if message.content:
        payload["content"] = message.content
    if message.tool_calls:
        payload["tool_calls"] = [
            {
                "id": call.id,
                "type": "function",
                "function": {
                    "name": call.name,
                    "arguments": call.arguments,
                },
            }
            for call in message.tool_calls
        ]
    if message.role == "tool" and message.tool_name:
        payload["tool_name"] = message.tool_name
    return payload


def _parse_tool_calls(raw_calls: list[dict[str, Any]]) -> list[ToolCall]:
    parsed: list[ToolCall] = []
    for index, call in enumerate(raw_calls):
        function = call.get("function", {})
        name = function.get("name", "")
        arguments = _parse_arguments(function.get("arguments", {}))
        call_id = call.get("id") or f"call_{index}_{uuid.uuid4().hex[:8]}"
        if not name:
            logger.warning("Skipping tool call without name: %s", call)
            continue
        parsed.append(ToolCall(id=call_id, name=name, arguments=arguments))
    return parsed


def _parse_arguments(raw_arguments: Any) -> dict[str, Any]:
    if isinstance(raw_arguments, dict):
        return raw_arguments
    if isinstance(raw_arguments, str):
        try:
            loaded = json.loads(raw_arguments)
            if isinstance(loaded, dict):
                return loaded
        except json.JSONDecodeError:
            logger.warning("Could not parse tool arguments JSON: %s", raw_arguments)
    return {}
