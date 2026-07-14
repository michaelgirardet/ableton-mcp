"""Tests for write-intent detection."""

from chat_cli.orchestrator.write_intent import is_write_intent


def test_write_intent_detects_create_on_track() -> None:
    assert is_write_intent("Mets 4 accords trap sur la piste midi 0")


def test_write_intent_detects_load_wavetable() -> None:
    assert is_write_intent("Charge Wavetable sur la piste 0")


def test_write_intent_ignores_read_question() -> None:
    assert not is_write_intent("Quel est le tempo actuel ?")


def test_write_intent_ignores_empty() -> None:
    assert not is_write_intent("")
