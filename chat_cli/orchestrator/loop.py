"""Agent loop: LLM reasoning interleaved with MCP tool execution."""

import inspect
import json
import logging
import uuid
from dataclasses import dataclass, field
from typing import Any

from rich.console import Console

from chat_cli.config import Settings
from chat_cli.mcp.client import AbletonMcpClient
from chat_cli.mcp.tool_filter import filter_tools_for_provider
from chat_cli.mcp.tool_args import (
    content_looks_like_simulated_tools,
    normalize_tool_arguments,
    recover_tool_calls_from_content,
    validate_resolved_tool_name,
)
from chat_cli.mcp.tools import mcp_tools_to_definitions
from chat_cli.orchestrator.composition_plan import (
    build_composition_plan,
    format_plan_for_system_prompt,
    is_composition_request,
)
from chat_cli.orchestrator.context import load_session_context
from chat_cli.orchestrator.events import AgentEvent, AgentEventHandler
from chat_cli.knowledge.retriever import retrieve_knowledge_context
from chat_cli.orchestrator.session_summary import (
    build_session_summary,
    parse_session_snapshot,
    try_fast_answer,
)
from chat_cli.orchestrator.write_intent import (
    NOTES_AFTER_CLIP_NUDGE,
    WRITE_RETRY_NUDGE,
    content_claims_action_completed,
    is_write_intent,
    needs_notes_after_clip,
)
from chat_cli.prompts.system import build_system_message
from chat_cli.providers.base import ChatMessage, LLMProvider, ToolCall, ToolDefinition
from chat_cli.providers.factory import get_provider

logger = logging.getLogger(__name__)


@dataclass
class AgentRunResult:
    """Outcome of a single agent run."""

    answer: str
    tool_calls_executed: list[str] = field(default_factory=list)
    tool_events: list[dict[str, Any]] = field(default_factory=list)
    rounds: int = 0


class AgentOrchestrator:
    """Coordinates the LLM and Ableton MCP tool calls."""

    def __init__(
        self,
        settings: Settings,
        mcp_client: AbletonMcpClient,
        provider: LLMProvider | None = None,
        console: Console | None = None,
        on_event: AgentEventHandler | None = None,
    ) -> None:
        self._settings = settings
        self._mcp_client = mcp_client
        self._provider = provider or get_provider(settings)
        self._console = console
        self._on_event = on_event

    async def run(
        self,
        user_prompt: str,
        history: list[ChatMessage] | None = None,
    ) -> AgentRunResult:
        """Execute the full prompt -> LLM -> tools -> LLM loop."""
        session_context = await load_session_context(self._mcp_client)
        snapshot = parse_session_snapshot(session_context)
        session_summary = build_session_summary(snapshot) if snapshot else None
        knowledge_context = retrieve_knowledge_context(
            user_prompt,
            snapshot,
            mode=self._settings.chat_mode,
        )

        plan_context = None
        if self._settings.chat_mode == "compose" or is_composition_request(user_prompt):
            plan = build_composition_plan(user_prompt)
            if plan:
                plan_context = format_plan_for_system_prompt(plan)
                await self._emit("plan", plan=plan.to_dict(), markdown=plan.to_markdown())

        fast_answer = try_fast_answer(user_prompt, snapshot)
        if fast_answer:
            await self._emit("assistant", content=fast_answer, fast_path=True)
            return AgentRunResult(answer=fast_answer, tool_calls_executed=[], rounds=0)

        mcp_tools = await self._mcp_client.list_tools()
        mcp_tools = filter_tools_for_provider(
            mcp_tools,
            self._settings.llm_provider,
            self._settings.ollama_tool_set,
        )
        tool_definitions = _mcp_tools_to_provider_tools(mcp_tools)
        tool_names = [tool.name for tool in mcp_tools]
        valid_tools = set(tool_names)

        messages: list[ChatMessage] = [
            ChatMessage(
                role="system",
                content=build_system_message(
                    session_context,
                    tool_names,
                    session_summary,
                    knowledge_context,
                    plan_context,
                ),
            ),
        ]
        if history:
            messages.extend(history)
        messages.append(ChatMessage(role="user", content=user_prompt))

        executed: list[str] = []
        tool_events: list[dict[str, Any]] = []
        final_answer = ""
        write_retry_done = False

        for round_index in range(1, self._settings.max_tool_rounds + 1):
            await self._emit("llm_start", round=round_index)
            response = await self._provider.chat(messages, tool_definitions)
            await self._emit("llm_end", round=round_index)
            assistant = _recover_assistant_tool_calls(response.message)

            if not assistant.tool_calls:
                should_retry = (
                    not write_retry_done
                    and not executed
                    and (
                        is_write_intent(user_prompt)
                        or content_looks_like_simulated_tools(assistant.content)
                        or content_claims_action_completed(assistant.content)
                    )
                )
                if should_retry:
                    write_retry_done = True
                    logger.info(
                        "Write intent or simulated tools without executable calls; nudging (round %d)",
                        round_index,
                    )
                    messages.append(assistant)
                    messages.append(
                        ChatMessage(role="user", content=WRITE_RETRY_NUDGE)
                    )
                    continue

                messages.append(assistant)
                final_answer = assistant.content.strip() or "(No text response from model)"
                if not executed and content_claims_action_completed(final_answer):
                    final_answer = (
                        "⚠️ Aucun outil MCP n'a été exécuté — cette confirmation est "
                        "probablement incorrecte. Vérifiez dans Ableton.\n\n"
                        + final_answer
                    )
                await self._emit(
                    "assistant",
                    round=round_index,
                    content=final_answer,
                )
                return AgentRunResult(
                    answer=final_answer,
                    tool_calls_executed=executed,
                    tool_events=tool_events,
                    rounds=round_index,
                )

            messages.append(assistant)

            await self._emit(
                "round_start",
                round=round_index,
                tool_count=len(assistant.tool_calls),
            )
            if self._console:
                self._console.print(
                    f"[bold cyan]Round {round_index}[/bold cyan]: "
                    f"{len(assistant.tool_calls)} tool call(s)"
                )

            for tool_call in assistant.tool_calls:
                tool_name, validation_error = validate_resolved_tool_name(
                    tool_call.name,
                    valid_tools,
                )
                event_base = {
                    "round": round_index,
                    "name": tool_name,
                    "arguments": tool_call.arguments,
                }
                if tool_name != tool_call.name:
                    logger.info(
                        "Resolved tool alias %s -> %s",
                        tool_call.name,
                        tool_name,
                    )
                if validation_error:
                    tool_result = (
                        f"Tool error: {validation_error} "
                        "Retry with a valid tool name from the list."
                    )
                    executed.append(tool_name)
                    event = {**event_base, "result": tool_result, "error": True}
                    tool_events.append(event)
                    await self._emit("tool_result", **event)
                    self._print_tool_call(tool_name, None)
                    self._print_tool_result(tool_result)
                    messages.append(
                        ChatMessage(
                            role="tool",
                            content=tool_result,
                            tool_name=tool_name,
                        )
                    )
                    continue

                try:
                    tool_arguments = normalize_tool_arguments(
                        tool_name, tool_call.arguments
                    )
                except ValueError as exc:
                    tool_result = (
                        f"Tool error: invalid arguments for {tool_name}: {exc}. "
                        "Retry the tool call with correctly typed arguments."
                    )
                    executed.append(tool_name)
                    event = {**event_base, "result": tool_result, "error": True}
                    tool_events.append(event)
                    await self._emit("tool_result", **event)
                    self._print_tool_call(tool_name, None)
                    self._print_tool_result(tool_result)
                    messages.append(
                        ChatMessage(
                            role="tool",
                            content=tool_result,
                            tool_name=tool_name,
                        )
                    )
                    continue

                await self._emit(
                    "tool_call",
                    round=round_index,
                    name=tool_name,
                    arguments=tool_arguments,
                )
                self._print_tool_call(
                    tool_name,
                    json.dumps(tool_arguments, ensure_ascii=False),
                )
                try:
                    tool_result = await self._mcp_client.call_tool(
                        tool_name,
                        tool_arguments,
                    )
                    is_error = tool_result.startswith("Error")
                except Exception as exc:
                    tool_result = (
                        f"Tool error: {exc}. "
                        "Fix the arguments and call the tool again in the next step."
                    )
                    is_error = True
                    logger.exception("Tool call failed: %s", tool_name)

                executed.append(tool_name)
                preview = tool_result if len(tool_result) <= 300 else tool_result[:300] + "..."
                event = {
                    **event_base,
                    "arguments": tool_arguments,
                    "result": tool_result,
                    "preview": preview,
                    "error": is_error,
                }
                tool_events.append(event)
                await self._emit("tool_result", **event)
                self._print_tool_result(preview)

                messages.append(
                    ChatMessage(
                        role="tool",
                        content=tool_result,
                        tool_name=tool_name,
                    )
                )

            if needs_notes_after_clip(user_prompt, executed, tool_events):
                logger.info(
                    "create_clip done without notes; nudging add_notes_to_clip (round %d)",
                    round_index,
                )
                messages.append(ChatMessage(role="user", content=NOTES_AFTER_CLIP_NUDGE))
                continue

        final_answer = "Stopped: maximum tool rounds reached without a final answer."
        await self._emit("assistant", content=final_answer, round=self._settings.max_tool_rounds)
        return AgentRunResult(
            answer=final_answer,
            tool_calls_executed=executed,
            tool_events=tool_events,
            rounds=self._settings.max_tool_rounds,
        )

    async def _emit(self, event_type: str, **data: Any) -> None:
        if not self._on_event:
            return
        event = AgentEvent(type=event_type, data=data)
        result = self._on_event(event)
        if inspect.isawaitable(result):
            await result

    def _print_tool_call(self, name: str, arguments: str | None) -> None:
        if not self._console:
            return
        if arguments is None:
            self._console.print(f"  [yellow]→[/yellow] {name}(...)")
            return
        self._console.print(f"  [yellow]→[/yellow] {name}({arguments})")

    def _print_tool_result(self, preview: str) -> None:
        if self._console:
            self._console.print(f"  [green]←[/green] {preview}")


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


def _recover_assistant_tool_calls(message: ChatMessage) -> ChatMessage:
    """Promote bracket/JSON tool calls written in assistant text to real tool_calls."""
    if message.tool_calls:
        return message
    recovered = recover_tool_calls_from_content(message.content)
    if not recovered:
        return message
    logger.info(
        "Recovered %d tool call(s) in orchestrator from assistant text",
        len(recovered),
    )
    return ChatMessage(
        role=message.role,
        content=message.content,
        tool_calls=[
            ToolCall(
                id=f"recovered_{index}_{uuid.uuid4().hex[:8]}",
                name=call["name"],
                arguments=call["arguments"],
            )
            for index, call in enumerate(recovered)
        ],
    )
