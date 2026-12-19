"""Retrieve relevant Ableton documentation for agent context and UI hints."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

_KNOWLEDGE_ROOT = Path(__file__).resolve().parent.parent.parent / "knowledge"
_INDEX_PATH = _KNOWLEDGE_ROOT / "index.json"
_DEFAULT_MAX_CHARS = 4500


@lru_cache(maxsize=1)
def _load_index() -> dict[str, Any]:
    if not _INDEX_PATH.exists():
        return {"devices": {}, "concepts": {}, "recipes": []}
    return json.loads(_INDEX_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=128)
def _read_doc(relative_path: str) -> str:
    local_path = _KNOWLEDGE_ROOT / "local" / relative_path
    path = local_path if local_path.exists() else _KNOWLEDGE_ROOT / relative_path
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8").strip()


def knowledge_root() -> Path:
    """Return the knowledge directory path."""
    return _KNOWLEDGE_ROOT


def extract_session_devices(snapshot: dict[str, Any] | None) -> list[dict[str, Any]]:
    """List devices found in a session snapshot."""
    if not snapshot:
        return []

    found: list[dict[str, Any]] = []
    tracks = snapshot.get("tracks")
    if not isinstance(tracks, list):
        return found

    for track in tracks:
        if not isinstance(track, dict):
            continue
        track_index = track.get("index")
        track_name = track.get("name", "")
        devices = track.get("devices")
        if not isinstance(devices, list):
            continue
        for device in devices:
            if not isinstance(device, dict):
                continue
            found.append(
                {
                    "track_index": track_index,
                    "track_name": track_name,
                    "device_index": device.get("index"),
                    "name": device.get("name", ""),
                    "class_name": device.get("class_name", ""),
                    "type": device.get("type", ""),
                }
            )
    return found


def _normalize_text(text: str) -> str:
    return text.strip().lower()


def _score_aliases(text: str, aliases: list[str]) -> int:
    normalized = _normalize_text(text)
    score = 0
    for alias in aliases:
        token = alias.lower().strip()
        if not token:
            continue
        if token in normalized:
            score += len(token.split()) + 2
    return score


def _truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3].rstrip() + "..."


def _device_doc_entry(class_name: str, entry: dict[str, Any]) -> str:
    doc_path = entry.get("doc", "")
    body = _read_doc(doc_path) if doc_path else ""
    if not body:
        return ""

    display_name = entry.get("display_name", class_name)
    key_params = entry.get("key_params") or []
    header = f"### {display_name} (class: {class_name})"
    if key_params:
        header += f"\nKey parameters: {', '.join(key_params)}"
    return f"{header}\n{body}"


def _normalize_mode(mode: str | None) -> str:
    normalized = (mode or "auto").strip().lower()
    if normalized in {"compose", "mix", "lyrics", "auto"}:
        return normalized
    return "auto"


def _recipe_matches_mode(recipe_modes: list[str] | None, mode: str) -> bool:
    if not recipe_modes:
        return mode == "auto"
    if mode == "auto":
        return True
    return mode in recipe_modes


def _load_recipe_docs(user_prompt: str, mode: str, max_chars: int = 2000) -> str:
    index = _load_index()
    recipe_docs: dict[str, Any] = index.get("recipe_docs", {})
    if not recipe_docs:
        return ""

    scored: list[tuple[int, str, dict[str, Any]]] = []
    for recipe_id, entry in recipe_docs.items():
        entry_modes = entry.get("modes", ["auto"])
        if not _recipe_matches_mode(entry_modes, mode):
            continue
        score = _score_aliases(user_prompt, entry.get("aliases", []))
        if mode == "compose" and recipe_id == "techno-drop":
            score += 1
        if mode == "mix" and recipe_id == "voice-mix":
            score += 1
        scored.append((score, recipe_id, entry))

    scored.sort(key=lambda item: item[0], reverse=True)
    sections: list[str] = []
    for _, recipe_id, entry in scored[:2]:
        body = _read_doc(entry.get("doc", ""))
        if body:
            sections.append(f"### Recipe: {recipe_id}\n{body}")

    if not sections and mode != "auto":
        for _, recipe_id, entry in list(recipe_docs.items())[:1]:
            body = _read_doc(entry.get("doc", ""))
            if body:
                sections.append(f"### Recipe: {recipe_id}\n{body}")

    return _truncate("\n\n".join(sections), max_chars)


def retrieve_knowledge_context(
    user_prompt: str,
    snapshot: dict[str, Any] | None = None,
    max_chars: int = _DEFAULT_MAX_CHARS,
    mode: str | None = None,
) -> str:
    """Build a compact documentation excerpt for the LLM system prompt."""
    index = _load_index()
    normalized_mode = _normalize_mode(mode)
    sections: list[str] = []
    used_slugs: set[str] = set()

    recipe_context = _load_recipe_docs(user_prompt, normalized_mode)
    if recipe_context:
        sections.append(recipe_context)

    session_devices = extract_session_devices(snapshot)
    devices_index: dict[str, Any] = index.get("devices", {})

    for device in session_devices:
        class_name = device.get("class_name", "")
        entry = devices_index.get(class_name)
        if not entry:
            continue
        slug = entry.get("doc", "")
        if slug in used_slugs:
            continue
        chunk = _device_doc_entry(class_name, entry)
        if chunk:
            sections.append(chunk)
            used_slugs.add(slug)

    concepts_index: dict[str, Any] = index.get("concepts", {})
    concept_scores: list[tuple[int, str, dict[str, Any]]] = []
    for concept_id, entry in concepts_index.items():
        aliases = entry.get("aliases", [])
        score = _score_aliases(user_prompt, aliases)
        if score > 0:
            concept_scores.append((score, concept_id, entry))

    concept_scores.sort(key=lambda item: item[0], reverse=True)
    for _, concept_id, entry in concept_scores[:2]:
        doc_path = entry.get("doc", "")
        if doc_path in used_slugs:
            continue
        body = _read_doc(doc_path)
        if not body:
            continue
        display_name = entry.get("display_name", concept_id)
        sections.append(f"### Concept: {display_name}\n{body}")
        used_slugs.add(doc_path)

    prompt_scores: list[tuple[int, str, dict[str, Any]]] = []
    for class_name, entry in devices_index.items():
        if entry.get("doc") in used_slugs:
            continue
        score = _score_aliases(user_prompt, entry.get("aliases", []))
        if score > 0:
            prompt_scores.append((score, class_name, entry))

    prompt_scores.sort(key=lambda item: item[0], reverse=True)
    for _, class_name, entry in prompt_scores[:3]:
        doc_path = entry.get("doc", "")
        if doc_path in used_slugs:
            continue
        chunk = _device_doc_entry(class_name, entry)
        if chunk:
            sections.append(chunk)
            used_slugs.add(doc_path)

    if not sections:
        return ""

    header = (
        "Ableton Live documentation (use with get_device_parameters / "
        "set_device_parameter — parameter names must match Live exactly):"
    )
    return _truncate(f"{header}\n\n" + "\n\n".join(sections), max_chars)


def list_suggestions(
    snapshot: dict[str, Any] | None = None,
    limit: int = 6,
    mode: str | None = None,
) -> list[dict[str, str]]:
    """Return prompt suggestion chips for the UI."""
    index = _load_index()
    recipes: list[dict[str, Any]] = index.get("recipes", [])
    if not recipes:
        return []

    normalized_mode = _normalize_mode(mode)

    normalized_devices = {
        device.get("class_name", "").lower()
        for device in extract_session_devices(snapshot)
    }
    scored: list[tuple[int, dict[str, Any]]] = []

    for recipe in recipes:
        if not _recipe_matches_mode(recipe.get("modes"), normalized_mode):
            continue
        score = 0
        tags = [str(tag).lower() for tag in recipe.get("tags", [])]
        for tag in tags:
            if tag in normalized_devices:
                score += 3
            if tag in {"eq", "compressor", "reverb", "midi", "mix", "session"}:
                score += 1
        scored.append((score, recipe))

    scored.sort(key=lambda item: item[0], reverse=True)
    suggestions: list[dict[str, str]] = []
    for _, recipe in scored[:limit]:
        label = recipe.get("label", "").strip()
        prompt = recipe.get("prompt", "").strip()
        if label and prompt:
            suggestions.append({"label": label, "prompt": prompt})
    return suggestions


def format_track_devices_for_ui(snapshot: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Structured track + device list for the session panel."""
    if not snapshot:
        return []

    rows: list[dict[str, Any]] = []
    tracks = snapshot.get("tracks")
    if not isinstance(tracks, list):
        return rows

    index = _load_index()
    devices_index: dict[str, Any] = index.get("devices", {})

    for track in tracks:
        if not isinstance(track, dict):
            continue
        devices = track.get("devices")
        if not isinstance(devices, list):
            devices = []

        device_labels: list[dict[str, str]] = []
        for device in devices:
            if not isinstance(device, dict):
                continue
            class_name = device.get("class_name", "")
            entry = devices_index.get(class_name, {})
            device_labels.append(
                {
                    "name": device.get("name") or entry.get("display_name") or class_name,
                    "class_name": class_name,
                    "type": device.get("type", ""),
                    "hint": ", ".join((entry.get("key_params") or [])[:4]),
                }
            )

        rows.append(
            {
                "index": track.get("index"),
                "name": track.get("name", "Sans nom"),
                "volume": track.get("volume"),
                "mute": track.get("mute"),
                "solo": track.get("solo"),
                "devices": device_labels,
            }
        )
    return rows


def parameter_hint(class_name: str, parameter_name: str) -> str | None:
    """Short hint for a device parameter shown in the tool log."""
    entry = _load_index().get("devices", {}).get(class_name)
    if not entry:
        return None
    key_params = entry.get("key_params") or []
    if parameter_name in key_params:
        return f"Paramètre clé de {entry.get('display_name', class_name)}"
    return None
