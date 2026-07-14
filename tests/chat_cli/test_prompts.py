"""Tests for system prompt helpers."""

from chat_cli.prompts.system import build_system_message


def test_build_system_message_without_context() -> None:
    message = build_system_message()
    assert "Ableton Live" in message
    assert "session snapshot" not in message.lower()


def test_build_system_message_with_context() -> None:
    message = build_system_message(session_context='{"tempo": 120}')
    assert '{"tempo": 120}' in message
    assert "session snapshot" in message.lower()


def test_build_system_message_with_tool_names() -> None:
    message = build_system_message(tool_names=["create_midi_track", "set_tempo"])
    assert "create_midi_track" in message
    assert "Available MCP tools" in message


def test_build_system_message_with_knowledge_context() -> None:
    message = build_system_message(knowledge_context="### EQ Eight\nCut lows with high-pass.")
    assert "EQ Eight" in message
    assert "get_device_parameters" in message


def test_build_system_message_with_plan_context() -> None:
    message = build_system_message(plan_context="## Plan: Drop techno")
    assert "Drop techno" in message


def test_build_system_message_mentions_wavetable_and_search_browser() -> None:
    message = build_system_message()
    assert "search_browser" in message
    assert "Wavetable" in message
    assert "search_presets" in message

