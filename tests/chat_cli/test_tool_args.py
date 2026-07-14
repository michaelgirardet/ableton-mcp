"""Tests for MCP tool argument normalization."""

from chat_cli.mcp.tool_args import (
    extract_tool_calls_from_content,
    normalize_notes_list,
    normalize_tool_arguments,
    resolve_tool_name,
    validate_resolved_tool_name,
)


def test_resolve_tool_alias_create_track() -> None:
    assert resolve_tool_name("create_track") == "create_midi_track"


def test_resolve_tool_alias_search_presets() -> None:
    assert resolve_tool_name("search_presets") == "search_browser"
    assert resolve_tool_name("search_for_presets") == "search_browser"


def test_validate_resolved_tool_name_accepts_alias() -> None:
    valid = {"search_browser", "create_midi_track"}
    name, error = validate_resolved_tool_name("search_presets", valid)
    assert name == "search_browser"
    assert error is None


def test_validate_resolved_tool_name_rejects_unknown() -> None:
    valid = {"search_browser"}
    name, error = validate_resolved_tool_name("search_for_sounds", valid)
    assert name == "search_for_sounds"
    assert error is not None
    assert "search_browser" in error


def test_normalize_notes_from_python_string() -> None:
    raw = "[{'note': 60, 'start_time': 0, 'duration': 4, 'velocity': 100}]"
    notes = normalize_notes_list(raw)
    assert notes == [{"pitch": 60, "start_time": 0, "duration": 4, "velocity": 100}]


def test_normalize_add_notes_tool_arguments() -> None:
    arguments = {
        "track_index": 0,
        "clip_index": 0,
        "mode": "replace",
        "notes": "[{'pitch': 60, 'start_time': 0, 'duration': 4, 'velocity': 100}]",
    }
    normalized = normalize_tool_arguments("add_notes_to_clip", arguments)
    assert isinstance(normalized["notes"], list)
    assert normalized["notes"][0]["pitch"] == 60


def test_extract_tool_calls_from_markdown_codeblock() -> None:
    content = """I'll duplicate the clip.
```json
{
  "name": "duplicate_to_arrangement",
  "arguments": {
    "track_index": 0,
    "clip_index": 0,
    "destination_time": 0.0
  }
}
```
"""
    calls = extract_tool_calls_from_content(content)
    assert len(calls) == 1
    assert calls[0]["name"] == "duplicate_to_arrangement"
    assert calls[0]["arguments"]["track_index"] == 0
