"""Tests for MCP tool filtering."""

from chat_cli.mcp.client import McpToolInfo
from chat_cli.mcp.tool_filter import ESSENTIAL_TOOL_NAMES, filter_tools_for_provider


def test_filter_tools_essential_mode() -> None:
    tools = [
        McpToolInfo("get_session_info", "info", {}),
        McpToolInfo("get_browser_tree", "tree", {}),
        McpToolInfo("create_midi_track", "create", {}),
    ]
    filtered = filter_tools_for_provider(tools, "ollama", "essential")
    names = {tool.name for tool in filtered}
    assert names == {"get_session_info", "create_midi_track"}


def test_filter_tools_full_mode() -> None:
    tools = [
        McpToolInfo("get_session_info", "info", {}),
        McpToolInfo("get_browser_tree", "tree", {}),
    ]
    filtered = filter_tools_for_provider(tools, "ollama", "full")
    assert len(filtered) == 2


def test_essential_set_includes_session_tools() -> None:
    assert "get_session_info" in ESSENTIAL_TOOL_NAMES
    assert "get_session_snapshot" in ESSENTIAL_TOOL_NAMES
