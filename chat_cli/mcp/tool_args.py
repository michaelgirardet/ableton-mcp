"""Normalize MCP tool arguments from local LLMs (Ollama)."""

import ast
import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

# Common hallucinated tool names -> actual MCP tool names
TOOL_ALIASES: dict[str, str] = {
    "create_track": "create_midi_track",
    "new_track": "create_midi_track",
    "add_track": "create_midi_track",
    "create_midi_track": "create_midi_track",
    "get_tempo": "get_session_info",
    "session_info": "get_session_info",
    "load_instrument": "load_instrument_or_effect",
    "load_effect": "load_instrument_or_effect",
    "load_device": "load_instrument_or_effect",
    "play": "start_playback",
    "start_play": "start_playback",
    "stop": "stop_playback",
    "stop_play": "stop_playback",
    "set_volume": "set_track_volume",
    "set_pan": "set_track_pan",
    "mute_track": "set_track_mute",
    "solo_track": "set_track_solo",
    "add_notes": "add_notes_to_clip",
    "write_notes": "add_notes_to_clip",
    "search_presets": "search_browser",
    "search_for_presets": "search_browser",
    "search_preset": "search_browser",
    "find_preset": "search_browser",
    "browse_presets": "search_browser",
    "get_browser_tree": "get_browser_tree",
}


def resolve_tool_name(name: str) -> str:
    """Map common model hallucinations to registered MCP tool names."""
    trimmed = name.strip()
    return TOOL_ALIASES.get(trimmed, trimmed)


def validate_resolved_tool_name(
    name: str,
    valid_tools: set[str] | list[str],
) -> tuple[str, str | None]:
    """Resolve aliases and check the tool exists in the MCP registry."""
    resolved = resolve_tool_name(name)
    valid = set(valid_tools)
    if resolved in valid:
        return resolved, None
    hint = ""
    if "search" in name.lower() or "preset" in name.lower():
        hint = " Use search_browser to find instruments, effects, or presets."
    return resolved, (
        f"Unknown tool '{name}' (resolved: '{resolved}').{hint} "
        f"Valid tools: {', '.join(sorted(valid))}"
    )


def parse_json_like(value: Any) -> Any:
    """Parse a JSON or Python-literal string into structured data."""
    if not isinstance(value, str):
        return value

    text = value.strip()
    if not text:
        return value

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError):
        pass

    return value


def normalize_midi_note(note: Any) -> dict[str, Any]:
    """Normalize a single MIDI note dict (note -> pitch, etc.)."""
    if not isinstance(note, dict):
        raise ValueError(f"Each note must be an object, got {type(note).__name__}")

    normalized = dict(note)
    if "pitch" not in normalized and "note" in normalized:
        normalized["pitch"] = normalized.pop("note")
    return normalized


def normalize_notes_list(notes: Any) -> list[dict[str, Any]]:
    """Coerce Ollama's stringified note arrays into a list of note dicts."""
    parsed = parse_json_like(notes)
    if not isinstance(parsed, list):
        raise ValueError(
            f"'notes' must be a list of note objects, got {type(parsed).__name__}"
        )
    return [normalize_midi_note(note) for note in parsed]


def normalize_tool_arguments(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Fix common argument shapes emitted by local models before MCP validation."""
    tool_name = resolve_tool_name(tool_name)
    if not arguments:
        return arguments

    normalized = dict(arguments)

    if tool_name == "add_notes_to_clip" and "notes" in normalized:
        normalized["notes"] = normalize_notes_list(normalized["notes"])

    if tool_name == "set_device_parameters" and "parameters" in normalized:
        parameters = parse_json_like(normalized["parameters"])
        if isinstance(parameters, list):
            normalized["parameters"] = parameters

    return normalized


def extract_tool_calls_from_content(content: str) -> list[dict[str, Any]]:
    """Fallback: parse tool calls written as JSON in assistant text."""
    if not content.strip():
        return []

    extracted: list[dict[str, Any]] = []

    for block in re.findall(r"```(?:json|python)?\s*(.*?)```", content, flags=re.DOTALL):
        call = _parse_tool_call_object(block.strip())
        if call:
            extracted.append(call)

    for match in re.finditer(r"\{[^{}]*\"name\"\s*:\s*\"[^\"]+\"[^{}]*\"arguments\"\s*:\s*\{[^{}]*\}[^{}]*\}", content, flags=re.DOTALL):
        call = _parse_tool_call_object(match.group(0))
        if call:
            extracted.append(call)

    if not extracted:
        call = _parse_tool_call_object(content.strip())
        if call:
            extracted.append(call)

    return _dedupe_tool_calls(extracted)


def _dedupe_tool_calls(calls: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for call in calls:
        key = json.dumps(call, sort_keys=True, default=str)
        if key in seen:
            continue
        seen.add(key)
        unique.append(call)
    return unique


def _parse_tool_call_object(text: str) -> dict[str, Any] | None:
    parsed = parse_json_like(text)
    if not isinstance(parsed, dict):
        return None

    name = parsed.get("name") or parsed.get("tool")
    arguments = parsed.get("arguments", parsed.get("args", {}))
    if not name or not isinstance(name, str):
        return None
    if isinstance(arguments, str):
        arguments = parse_json_like(arguments)
    if not isinstance(arguments, dict):
        arguments = {}

    return {"name": resolve_tool_name(name), "arguments": arguments}
