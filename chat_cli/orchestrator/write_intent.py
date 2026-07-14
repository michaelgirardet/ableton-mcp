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


WRITE_RETRY_NUDGE = (
    "Tu dois EXÉCUTER la demande avec des appels d'outils MCP maintenant. "
    "Ne réponds pas en texte seul. Commence par get_track_info ou get_session_snapshot, "
    "puis enchaîne les outils listés (ex. search_browser, load_instrument_or_effect, "
    "create_clip, add_notes_to_clip). N'invente pas d'outils comme search_presets."
)
