"""Tests for system prompt helpers."""

from chat_cli.prompts.system import build_system_message


def test_build_system_message_without_context() -> None:
    message = build_system_message()
    assert "Ableton Live" in message
    assert "session snapshot" not in message.lower()


def test_build_system_message_with_context() -> None:
    message = build_system_message('{"tempo": 120}')
    assert '{"tempo": 120}' in message
    assert "session snapshot" in message.lower()
