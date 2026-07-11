"""Tests for MCP tool schema conversion."""

from chat_cli.mcp.tools import mcp_tools_to_definitions


class _FakeTool:
    def __init__(self, name: str, description: str, input_schema: dict) -> None:
        self.name = name
        self.description = description
        self.inputSchema = input_schema


def test_mcp_tools_to_definitions() -> None:
    tools = mcp_tools_to_definitions(
        [
            _FakeTool(
                "set_tempo",
                "Set session tempo",
                {
                    "type": "object",
                    "properties": {"tempo": {"type": "number"}},
                },
            )
        ]
    )
    assert len(tools) == 1
    assert tools[0].name == "set_tempo"
    assert tools[0].description == "Set session tempo"
    assert tools[0].parameters["type"] == "object"
