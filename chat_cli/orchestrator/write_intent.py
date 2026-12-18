"""Detect when the user expects the agent to execute MCP tools, not just explain."""

from __future__ import annotations

import re

_ACTION_VERBS = re.compile(
    r"\b("
    r"crée|créer|cree|ajoute|ajouter|charge|charger|mets|mettre|place|placer|"
    r"écris|ecris|compose|fais|fait|lance|démarre|demarre|duplique|nomme|renomme|"
    r"règle|regle|ajuste|mute|solo|load|create|add|set|fire|stop|start|duplicate|write"
    r")\b",
    re.IGNORECASE,
)

_READ_QUESTION = re.compile(
    r"^(quel(le)?s?|combien|est-ce que|qu['']est-ce|what|how many|which)\b",
    re.IGNORECASE,
)

_COMPLETION_CLAIM = re.compile(
    r"\b("
    r"added|created|loaded|set up|done|completed|successfully|"
    r"has been|have been|a été|créé|ajouté|chargé|"
    r"✅|✓"
    r")\b",
    re.IGNORECASE,
)

_NOTE_INTENT = re.compile(
    r"\b(accords?|notes?|mélodie|melodie|progression|chords?|motif|riff|mélodie)\b",
    re.IGNORECASE,
)

NOTES_AFTER_CLIP_NUDGE = (
    "Le clip MIDI vient d'être créé mais il est vide. Appelle add_notes_to_clip "
    "maintenant sur le même track_index et clip_index avec les notes demandées. "
    "Chaque note : pitch (0-127), start_time et duration en beats, velocity (ex. 100). "
    "N'annonce pas que c'est terminé tant que add_notes_to_clip n'a pas réussi."
)


def is_write_intent(user_prompt: str) -> bool:
    """Return True when the user likely wants Ableton modified via tools."""
    text = user_prompt.strip()
    if not text:
        return False
    if not _ACTION_VERBS.search(text):
        return False
    if _READ_QUESTION.match(text) and not re.search(
        r"\b(puis|ensuite|et|avec|puis)\b", text, re.IGNORECASE
    ):
        return False
    return True


def content_claims_action_completed(content: str) -> bool:
    """Return True when the assistant claims it already performed an action."""
    text = content.strip()
    if not text:
        return False
    return bool(_COMPLETION_CLAIM.search(text))


def user_requested_notes(user_prompt: str) -> bool:
    """Return True when the user asked for MIDI notes, chords, or a melody."""
    return bool(_NOTE_INTENT.search(user_prompt.strip()))


def needs_notes_after_clip(
    user_prompt: str,
    executed: list[str],
    tool_events: list[dict],
) -> bool:
    """Return True when create_clip succeeded but notes were never written."""
    if "add_notes_to_clip" in executed:
        return False
    if not user_requested_notes(user_prompt):
        return False
    for event in reversed(tool_events):
        if event.get("name") == "add_notes_to_clip":
            return False
        if event.get("name") == "create_clip" and not event.get("error"):
            return True
    return False


WRITE_RETRY_NUDGE = (
    "Tu dois EXÉCUTER la demande avec des appels d'outils MCP natifs maintenant. "
    "Ne réponds pas en texte seul et n'écris pas de pseudo-appels comme "
    '["search_browser", "Wavetable"]. Utilise les tool_calls du modèle. '
    "Commence par get_track_info ou get_session_snapshot, puis search_browser, "
    "puis load_instrument_or_effect avec le uri retourné."
)
