"""Reduce the tool surface exposed to local LLMs."""

from chat_cli.mcp.client import McpToolInfo

# Core tools local models handle more reliably than the full ~35-tool catalog.
ESSENTIAL_TOOL_NAMES: frozenset[str] = frozenset(
    {
        "get_session_info",
        "get_session_snapshot",
        "get_track_info",
        "create_midi_track",
        "create_audio_track",
        "set_track_name",
        "create_clip",
        "add_notes_to_clip",
        "get_clip_notes",
        "set_clip_name",
        "set_tempo",
        "load_instrument_or_effect",
        "search_browser",
        "fire_clip",
        "stop_clip",
        "get_scenes",
        "fire_scene",
        "set_scene_name",
        "start_playback",
        "stop_playback",
        "set_track_volume",
        "set_track_pan",
        "set_track_mute",
        "set_track_solo",
        "get_device_parameters",
        "set_device_parameter",
        "set_device_parameters",
    }
)


def filter_tools_for_provider(
    tools: list[McpToolInfo],
    provider: str,
    tool_set: str,
) -> list[McpToolInfo]:
    """Return full or essential tool list depending on configuration."""
    mode = (tool_set or "essential").strip().lower()
    if mode == "full":
        return tools
    if provider.lower() != "ollama" and mode != "essential":
        return tools
    filtered = [tool for tool in tools if tool.name in ESSENTIAL_TOOL_NAMES]
    return filtered or tools
