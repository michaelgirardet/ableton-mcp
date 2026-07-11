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
