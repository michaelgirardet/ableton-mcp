"""Parse Ableton session snapshots into LLM-friendly summaries."""

import json
import re
from typing import Any


def parse_session_snapshot(snapshot: str | None) -> dict[str, Any] | None:
    if not snapshot or snapshot.startswith("Error"):
        return None
    try:
        data = json.loads(snapshot)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def build_session_summary(snapshot: dict[str, Any]) -> str:
    """Human-readable facts the model can cite without calling tools."""
    lines = [
        f"- Tempo (BPM): {snapshot.get('tempo', '?')}",
        (
            f"- Signature: {snapshot.get('signature_numerator', '?')}/"
            f"{snapshot.get('signature_denominator', '?')}"
        ),
        f"- Pistes: {snapshot.get('track_count', '?')}",
        f"- Lecture en cours: {'oui' if snapshot.get('is_playing') else 'non'}",
    ]

    tracks = snapshot.get("tracks")
    if isinstance(tracks, list) and tracks:
        lines.append("- Détail des pistes:")
        for track in tracks[:12]:
            if not isinstance(track, dict):
                continue
            index = track.get("index", "?")
            name = track.get("name", "Sans nom")
            devices = track.get("devices")
            device_names = _format_device_names(devices)
            if device_names:
                lines.append(f"  • [{index}] {name} — {device_names}")
            else:
                lines.append(f"  • [{index}] {name}")

    lines.append(
        "- Pour le tempo exact: utiliser get_session_info ou lire la ligne "
        "'Tempo (BPM)' ci-dessus (déjà à jour)."
    )
    return "Faits session Ableton (faire confiance à ces valeurs):\n" + "\n".join(lines)


def try_fast_answer(user_prompt: str, snapshot: dict[str, Any] | None) -> str | None:
    """Answer simple read-only session questions without calling the LLM."""
    if not snapshot:
        return None

    text = user_prompt.strip().lower()
    if _looks_like_write_request(text):
        return None

    if _asks_tempo(text):
        tempo = snapshot.get("tempo")
        if tempo is None:
            return None
        signature = (
            f"{snapshot.get('signature_numerator', 4)}/"
            f"{snapshot.get('signature_denominator', 4)}"
        )
        playing = "oui" if snapshot.get("is_playing") else "non"
        return (
            f"Le tempo actuel de la session Ableton est **{tempo} BPM** "
            f"(signature {signature}, lecture: {playing})."
        )

    if _asks_track_count(text):
        count = snapshot.get("track_count")
        if count is None:
            return None
        return f"La session contient **{count}** piste(s) audio/MIDI."

    if _asks_session_overview(text):
        return build_session_summary(snapshot).replace(
            "Faits session Ableton (faire confiance à ces valeurs):",
            "Résumé de la session Ableton:",
        )

    return None


def _format_device_names(devices: Any) -> str:
    if not isinstance(devices, list) or not devices:
        return ""
    labels: list[str] = []
    for device in devices[:4]:
        if not isinstance(device, dict):
            continue
        label = device.get("name") or device.get("class_name")
        if label:
            labels.append(str(label))
    if len(devices) > 4:
        labels.append(f"+{len(devices) - 4}")
    return ", ".join(labels)


def _looks_like_write_request(text: str) -> bool:
    write_verbs = (
        "mets ",
        "met ",
        "change",
        "passe ",
        "modifie",
        "crée",
        "cree",
        "ajoute",
        "supprime",
        "set ",
        "create",
        "add ",
        "load ",
        "charge",
        "duplicate",
        "duplique",
    )
    return any(verb in text for verb in write_verbs)


def _asks_tempo(text: str) -> bool:
    if not re.search(r"\b(tempo|bpm)\b", text):
        return False
    return bool(
        re.search(
            r"(quel|quelle|quoi|combien|donne|lit|lis|current|actuel|session)",
            text,
        )
        or "?" in text
    )


def _asks_track_count(text: str) -> bool:
    return bool(
        re.search(r"\b(piste|track|pistes|tracks)\b", text)
        and re.search(r"(combien|nombre|how many|count)", text)
    )


def _asks_session_overview(text: str) -> bool:
    return bool(
        re.search(
            r"(résumé|resume|summary|overview|état|etat|session actuelle|"
            r"session en cours|décris|decris|describe)",
            text,
        )
    )
