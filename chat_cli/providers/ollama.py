"""Ollama LLM provider with native tool calling support."""

import json
import logging
import uuid
from typing import Any

import httpx

from chat_cli.mcp.tool_args import (
    is_plausible_tool_name,
    normalize_tool_arguments,
    recover_tool_calls_from_content,
    resolve_tool_name,
    sanitize_tool_name,
    strip_model_tokens,
)
from chat_cli.providers.ollama_errors import raise_if_connection_error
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
        temperature: float = 0.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout_seconds
        self._temperature = temperature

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
        payload["options"] = {"temperature": self._temperature}

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                response = await client.post(f"{self._base_url}/api/chat", json=payload)
            except httpx.HTTPError as exc:
                raise_if_connection_error(self._base_url, exc)
                raise
            if response.is_error:
                detail = _extract_ollama_error(response)
                logger.error("Ollama /api/chat failed: %s", detail)
                raise httpx.HTTPStatusError(
                    detail,
                    request=response.request,
                    response=response,
                )
            data = response.json()

        message_data = data.get("message", {})
        content = strip_model_tokens(message_data.get("content", "") or "")
        tool_calls = _parse_tool_calls(message_data.get("tool_calls", []))
        if not tool_calls and content:
            tool_calls = _parse_tool_calls_from_content(content)
        assistant = ChatMessage(
            role="assistant",
            content=content,
            tool_calls=tool_calls,
        )
        return ChatResponse(message=assistant, raw=data)


def _extract_ollama_error(response: httpx.Response) -> str:
    """Return a human-readable error from an Ollama HTTP error response."""
    try:
        body = response.json()
        if isinstance(body, dict) and body.get("error"):
            return f"Ollama error ({response.status_code}): {body['error']}"
    except (json.JSONDecodeError, ValueError):
        pass
    return (
        f"Ollama request failed ({response.status_code}): "
        f"{response.text[:500] or response.reason_phrase}"
    )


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
        raw_name = function.get("name", "")
        name = sanitize_tool_name(raw_name)
        if not name or not is_plausible_tool_name(name):
            logger.warning("Skipping malformed tool name: %r", raw_name)
            continue
        arguments = _parse_arguments(function.get("arguments", {}))
        call_id = call.get("id") or f"call_{index}_{uuid.uuid4().hex[:8]}"
        try:
            arguments = normalize_tool_arguments(name, arguments)
        except ValueError as exc:
            logger.warning("Skipping tool call %s with invalid args: %s", name, exc)
            continue
        parsed.append(ToolCall(id=call_id, name=resolve_tool_name(name), arguments=arguments))
    return parsed


def _parse_tool_calls_from_content(content: str) -> list[ToolCall]:
    parsed: list[ToolCall] = []
    for index, call in enumerate(recover_tool_calls_from_content(content)):
        parsed.append(
            ToolCall(
                id=f"content_{index}_{uuid.uuid4().hex[:8]}",
                name=call["name"],
                arguments=call["arguments"],
            )
        )
    if parsed:
        logger.info("Recovered %d tool call(s) from assistant text content", len(parsed))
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
