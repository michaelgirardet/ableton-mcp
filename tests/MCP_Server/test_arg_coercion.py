"""Tests for server-side argument coercion."""

from MCP_Server.arg_coercion import coerce_notes_argument


def test_coerce_notes_from_string_with_note_key() -> None:
    raw = "[{'note': 60, 'start_time': 0, 'duration': 4, 'velocity': 100}]"
    notes = coerce_notes_argument(raw)
    assert notes == [{"pitch": 60, "start_time": 0, "duration": 4, "velocity": 100}]
