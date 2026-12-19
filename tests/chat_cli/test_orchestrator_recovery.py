"""Tests for recovering simulated tool calls without hijacking user prompts."""

import asyncio
from typing import Any

from chat_cli.config import Settings
from chat_cli.mcp.client import McpToolInfo
from chat_cli.orchestrator.loop import AgentOrchestrator
from chat_cli.providers.base import ChatMessage, ChatResponse, LLMProvider, ToolDefinition


class _FakeMcpClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    async def get_session_snapshot(self) -> str:
        return '{"tempo": 120, "tracks": []}'

    async def list_tools(self) -> list[McpToolInfo]:
        return [
            McpToolInfo(
                name="get_track_info",
                description="Get track info",
                input_schema={"type": "object", "properties": {"track_index": {"type": "integer"}}},
            )
        ]

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> str:
        self.calls.append((name, arguments or {}))
        return f"called {name}"


class _RecordingProvider(LLMProvider):
    def __init__(self) -> None:
        self.called = False

    async def chat(
        self,
        messages: list[ChatMessage],
        tools: list[ToolDefinition],
    ) -> ChatResponse:
        self.called = True
        return ChatResponse(
            message=ChatMessage(role="assistant", content="Je vais inspecter la piste.")
        )


def test_user_prompt_with_example_tool_call_still_goes_through_llm() -> None:
    mcp = _FakeMcpClient()
    provider = _RecordingProvider()
    orchestrator = AgentOrchestrator(
        Settings(),
        mcp,  # type: ignore[arg-type]
        provider=provider,
    )

    result = asyncio.run(
        orchestrator.run('Comment utiliser get_track_info(0) sur la piste 0 ?')
    )

    assert provider.called
    assert mcp.calls == []
    assert "inspecter" in result.answer.lower()
