"""Agent loop: LLM reasoning interleaved with MCP tool execution."""

import json
import logging
from dataclasses import dataclass, field

from rich.console import Console

from chat_cli.config import Settings
from chat_cli.mcp.client import AbletonMcpClient
from chat_cli.mcp.tools import mcp_tools_to_definitions
from chat_cli.orchestrator.context import load_session_context
from chat_cli.prompts.system import build_system_message
from chat_cli.providers.base import ChatMessage, LLMProvider, ToolDefinition
from chat_cli.providers.factory import get_provider

logger = logging.getLogger(__name__)


@dataclass
class AgentRunResult:
    """Outcome of a single agent run."""

    answer: str
    tool_calls_executed: list[str] = field(default_factory=list)
    rounds: int = 0


class AgentOrchestrator:
    """Coordinates the LLM and Ableton MCP tool calls."""

    def __init__(
        self,
        settings: Settings,
        mcp_client: AbletonMcpClient,
        provider: LLMProvider | None = None,
        console: Console | None = None,
    ) -> None:
        self._settings = settings
        self._mcp_client = mcp_client
        self._provider = provider or get_provider(settings)
        self._console = console or Console()

    async def run(self, user_prompt: str) -> AgentRunResult:
        """Execute the full prompt -> LLM -> tools -> LLM loop."""
        mcp_tools = await self._mcp_client.list_tools()
        tool_definitions = _mcp_tools_to_provider_tools(mcp_tools)
        session_context = await load_session_context(self._mcp_client)

        messages: list[ChatMessage] = [
            ChatMessage(
                role="system",
                content=build_system_message(session_context),
            ),
            ChatMessage(role="user", content=user_prompt),
        ]

        executed: list[str] = []
        final_answer = ""

        for round_index in range(1, self._settings.max_tool_rounds + 1):
            response = await self._provider.chat(messages, tool_definitions)
            assistant = response.message
            messages.append(assistant)

            if not assistant.tool_calls:
                final_answer = assistant.content.strip() or "(No text response from model)"
                return AgentRunResult(
                    answer=final_answer,
                    tool_calls_executed=executed,
                    rounds=round_index,
                )

            self._console.print(
                f"[bold cyan]Round {round_index}[/bold cyan]: "
                f"{len(assistant.tool_calls)} tool call(s)"
            )

            for tool_call in assistant.tool_calls:
                label = f"{tool_call.name}({json.dumps(tool_call.arguments, ensure_ascii=False)})"
                self._console.print(f"  [yellow]→[/yellow] {label}")
                try:
                    tool_result = await self._mcp_client.call_tool(
                        tool_call.name,
                        tool_call.arguments,
                    )
                except Exception as exc:
                    tool_result = f"Tool error: {exc}"
                    logger.exception("Tool call failed: %s", tool_call.name)

                executed.append(tool_call.name)
                preview = tool_result if len(tool_result) <= 300 else tool_result[:300] + "..."
                self._console.print(f"  [green]←[/green] {preview}")

                messages.append(
                    ChatMessage(
                        role="tool",
                        content=tool_result,
                        tool_name=tool_call.name,
                    )
                )

        return AgentRunResult(
            answer="Stopped: maximum tool rounds reached without a final answer.",
            tool_calls_executed=executed,
            rounds=self._settings.max_tool_rounds,
        )


def _mcp_tools_to_provider_tools(mcp_tools: list) -> list[ToolDefinition]:
    """Bridge MCP tool metadata to provider tool definitions."""
    class _ToolAdapter:
        def __init__(self, name: str, description: str, input_schema: dict) -> None:
            self.name = name
            self.description = description
            self.inputSchema = input_schema

    adapters = [
        _ToolAdapter(tool.name, tool.description, tool.input_schema)
        for tool in mcp_tools
    ]
    return mcp_tools_to_definitions(adapters)
