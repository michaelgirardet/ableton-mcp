"""Tests for Ollama provider helpers."""

import json

from chat_cli.providers.ollama import _parse_arguments, _parse_tool_calls


def test_parse_arguments_from_dict() -> None:
    assert _parse_arguments({"tempo": 128}) == {"tempo": 128}


def test_parse_arguments_from_json_string() -> None:
    raw = json.dumps({"track_index": 0, "name": "Bass"})
    assert _parse_arguments(raw) == {"track_index": 0, "name": "Bass"}


def test_parse_tool_calls_assigns_ids() -> None:
    calls = _parse_tool_calls(
        [
            {
                "function": {
                    "name": "set_tempo",
                    "arguments": {"tempo": 120},
                }
            }
        ]
    )
    assert len(calls) == 1
    assert calls[0].name == "set_tempo"
    assert calls[0].arguments == {"tempo": 120}
    assert calls[0].id


def test_parse_tool_calls_skips_harmony_malformed_names() -> None:
    calls = _parse_tool_calls(
        [
            {
                "function": {
                    "name": "assistant<|channel|>commentary",
                    "arguments": {"track_index": 0},
                }
            },
            {
                "function": {
                    "name": "search_browser",
                    "arguments": {"query": "Wavetable"},
                }
            },
        ]
    )
    assert len(calls) == 1
    assert calls[0].name == "search_browser"


def test_parse_tool_calls_skips_load_without_uri() -> None:
    calls = _parse_tool_calls(
        [
            {
                "function": {
                    "name": "load_instrument_or_effect",
                    "arguments": {"track_index": 0, "device_name": "Wavetable"},
                }
            },
            {
                "function": {
                    "name": "get_track_info",
                    "arguments": {"track_index": 0},
                }
            },
        ]
    )
    assert len(calls) == 1
    assert calls[0].name == "get_track_info"


def test_parse_tool_calls_coerces_string_notes() -> None:
    calls = _parse_tool_calls(
        [
            {
                "function": {
                    "name": "add_notes_to_clip",
                    "arguments": {
                        "track_index": 0,
                        "clip_index": 0,
                        "notes": "[{'note': 60, 'start_time': 0, 'duration': 4, 'velocity': 100}]",
                    },
                }
            }
        ]
    )
    assert len(calls) == 1
    assert isinstance(calls[0].arguments["notes"], list)
    assert calls[0].arguments["notes"][0]["pitch"] == 60

