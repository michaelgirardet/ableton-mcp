"""Convert MCP tool metadata into LLM-facing schemas."""

from typing import Any

from chat_cli.providers.base import ToolDefinition


def mcp_tools_to_definitions(tools: list[Any]) -> list[ToolDefinition]:
    """Map MCP list_tools() entries to provider-agnostic tool definitions."""
    definitions: list[ToolDefinition] = []
    for tool in tools:
        input_schema = getattr(tool, "inputSchema", None) or {}
        if not isinstance(input_schema, dict):
            input_schema = {}
        definitions.append(
            ToolDefinition(
                name=tool.name,
                description=getattr(tool, "description", None) or tool.name,
                parameters=input_schema,
            )
        )
    return definitions
