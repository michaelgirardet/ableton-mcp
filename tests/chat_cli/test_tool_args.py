"""Tests for MCP tool argument normalization."""

from chat_cli.mcp.tool_args import (
    content_looks_like_simulated_tools,
    extract_tool_calls_from_content,
    is_plausible_tool_name,
    normalize_notes_list,
    normalize_tool_arguments,
    recover_tool_calls_from_content,
    resolve_tool_name,
    sanitize_tool_name,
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


def test_sanitize_tool_name_strips_harmony_tokens() -> None:
    assert sanitize_tool_name("assistant<|channel|>commentary") == "commentary"
    assert sanitize_tool_name("functions.search_browser") == "search_browser"


def test_is_plausible_tool_name() -> None:
    assert is_plausible_tool_name("search_browser")
    assert not is_plausible_tool_name("commentary")
    assert not is_plausible_tool_name("assistant<|channel|>commentary")


def test_load_instrument_requires_uri_not_device_name() -> None:
    import pytest

    with pytest.raises(ValueError, match="search_browser"):
        normalize_tool_arguments(
            "load_instrument_or_effect",
            {"track_index": 0, "device_name": "Wavetable"},
        )


def test_recover_function_call_add_notes_from_content() -> None:
    content = """add_notes_to_clip(0, 0, [
    {"pitch": 64, "start_time": 0,  "duration": 4, "velocity": 100},
    {"pitch": 60, "start_time": 4,  "duration": 4, "velocity": 100},
    {"pitch": 67, "start_time": 8,  "duration": 4, "velocity": 100},
    {"pitch": 62, "start_time": 12, "duration": 4, "velocity": 100}
])"""
    calls = recover_tool_calls_from_content(content)
    assert len(calls) == 1
    assert calls[0]["name"] == "add_notes_to_clip"
    assert calls[0]["arguments"]["track_index"] == 0
    assert calls[0]["arguments"]["clip_index"] == 0
    assert len(calls[0]["arguments"]["notes"]) == 4
    assert calls[0]["arguments"]["notes"][0]["pitch"] == 64


def test_recover_ignores_inline_function_mentions_in_prose() -> None:
    content = "Pour inspecter une piste, appelle get_track_info(0) puis search_browser(\"Wavetable\")."
    assert recover_tool_calls_from_content(content) == []
    assert not content_looks_like_simulated_tools(content)


def test_recover_bracket_tool_calls_from_content() -> None:
    content = """["get_track_info", 0]
["search_browser", "Wavetable"]
["load_instrument_or_effect", "<uri>"]
"""
    calls = recover_tool_calls_from_content(content)
    assert len(calls) == 2
    assert calls[0]["name"] == "get_track_info"
    assert calls[0]["arguments"] == {"track_index": 0}
    assert calls[1]["name"] == "search_browser"
    assert calls[1]["arguments"] == {"query": "Wavetable"}


def test_content_looks_like_simulated_tools() -> None:
    content = '["get_track_info", 0]\n["search_browser", "Wavetable"]'
    assert content_looks_like_simulated_tools(content)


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
