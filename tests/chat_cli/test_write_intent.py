"""Tests for write-intent detection."""

from chat_cli.orchestrator.write_intent import (
    content_claims_action_completed,
    is_write_intent,
    needs_notes_after_clip,
    user_requested_notes,
)


def test_write_intent_detects_create_on_track() -> None:
    assert is_write_intent("Mets 4 accords trap sur la piste midi 0")


def test_write_intent_detects_load_wavetable() -> None:
    assert is_write_intent("Charge Wavetable sur la piste 0")


def test_write_intent_ignores_read_question() -> None:
    assert not is_write_intent("Quel est le tempo actuel ?")


def test_write_intent_ignores_empty() -> None:
    assert not is_write_intent("")


def test_content_claims_action_completed_detects_false_success() -> None:
    text = "✅ A 4-beat clip has been added to Track 1 (slot 0)."
    assert content_claims_action_completed(text)


def test_content_claims_action_completed_ignores_neutral_text() -> None:
    assert not content_claims_action_completed("Voici comment créer un clip dans Ableton.")


def test_content_claims_action_completed_ignores_instructions() -> None:
    assert not content_claims_action_completed("Crée un clip puis ajoute les notes.")


def test_user_requested_notes_detects_accords() -> None:
    assert user_requested_notes("Mets 4 accords trap sur la piste 0")


def test_needs_notes_after_clip_when_create_clip_succeeded() -> None:
    prompt = "Crée un clip de 4 mesures avec 4 accords trap"
    executed = ["get_track_info", "create_clip"]
    tool_events = [
        {"name": "create_clip", "error": False, "result": "Created clip"},
    ]
    assert needs_notes_after_clip(prompt, executed, tool_events)


def test_needs_notes_after_clip_false_when_notes_added() -> None:
    prompt = "4 accords trap"
    executed = ["create_clip", "add_notes_to_clip"]
    tool_events = [
        {"name": "create_clip", "error": False},
        {"name": "add_notes_to_clip", "error": False},
    ]
    assert not needs_notes_after_clip(prompt, executed, tool_events)
