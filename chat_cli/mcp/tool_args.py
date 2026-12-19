"""Normalize MCP tool arguments from local LLMs (Ollama)."""

import ast
import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

# GPT-OSS / Harmony-style control tokens leaked into tool names or content
_HARMONY_TOKEN_RE = re.compile(r"<\|[^|>]+\|>")
_ASSISTANT_PREFIX_RE = re.compile(r"^assistant", re.IGNORECASE)
_VALID_TOOL_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
# Harmony / GPT-OSS channel names that are not MCP tools
_BLOCKED_TOOL_NAMES = frozenset(
    {
        "assistant",
        "commentary",
        "analysis",
        "final",
        "functions",
        "tool",
        "tools",
    }
)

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

# Positional args in bracket notation: ["tool", arg1, arg2] -> parameter names
_POSITIONAL_PARAM_ORDER: dict[str, list[str]] = {
    "get_track_info": ["track_index"],
    "get_session_info": [],
    "get_session_snapshot": [],
    "get_scenes": [],
    "search_browser": ["query"],
    "load_instrument_or_effect": ["track_index", "uri"],
    "set_tempo": ["tempo"],
    "create_midi_track": ["index"],
    "create_audio_track": ["index"],
    "create_clip": ["track_index", "clip_index", "length"],
    "fire_clip": ["track_index", "clip_index"],
    "stop_clip": ["track_index", "clip_index"],
    "set_track_name": ["track_index", "name"],
    "set_track_volume": ["track_index", "volume"],
    "set_track_pan": ["track_index", "pan"],
    "set_track_mute": ["track_index", "mute"],
    "set_track_solo": ["track_index", "solo"],
    "get_clip_notes": ["track_index", "clip_index"],
    "set_clip_name": ["track_index", "clip_index", "name"],
    "fire_scene": ["scene_index"],
    "set_scene_name": ["scene_index", "name"],
    "start_playback": [],
    "stop_playback": [],
}

_BRACKET_LINE_RE = re.compile(r"^\s*\[.+]\s*$")
_FUNCTION_CALL_LINE_RE = re.compile(r"^([a-z][a-z0-9_]*)\s*\(")


def sanitize_tool_name(name: str) -> str:
    """Strip model control tokens and prefixes from a tool name."""
    cleaned = name.strip()
    cleaned = _HARMONY_TOKEN_RE.sub("", cleaned)
    cleaned = _ASSISTANT_PREFIX_RE.sub("", cleaned)
    if "." in cleaned:
        cleaned = cleaned.rsplit(".", 1)[-1]
    return cleaned.strip()


def strip_model_tokens(text: str) -> str:
    """Remove Harmony-style tokens from assistant text before parsing."""
    return _HARMONY_TOKEN_RE.sub("", text)


def is_plausible_tool_name(name: str) -> bool:
    """Return True when the name looks like a registered MCP snake_case tool."""
    return bool(
        name
        and name not in _BLOCKED_TOOL_NAMES
        and _VALID_TOOL_NAME_RE.match(name)
    )


def resolve_tool_name(name: str) -> str:
    """Map common model hallucinations to registered MCP tool names."""
    trimmed = sanitize_tool_name(name)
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

    if tool_name == "load_instrument_or_effect":
        if "uri" not in normalized:
            device_hint = (
                normalized.get("device_name")
                or normalized.get("instrument")
                or normalized.get("device")
                or normalized.get("name")
            )
            if device_hint:
                raise ValueError(
                    f"load_instrument_or_effect requires 'uri' (from search_browser), "
                    f"not device_name. Call search_browser('{device_hint}') first, "
                    "then pass the uri field from the result."
                )

    return normalized


def extract_tool_calls_from_content(content: str) -> list[dict[str, Any]]:
    """Fallback: parse tool calls written as JSON or bracket lists in assistant text."""
    if not content.strip():
        return []

    extracted: list[dict[str, Any]] = []
    extracted.extend(_extract_function_call_tool_calls_from_content(content))
    extracted.extend(_extract_bracket_tool_calls_from_content(content))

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


def recover_tool_calls_from_content(content: str) -> list[dict[str, Any]]:
    """Parse and validate recoverable tool calls from assistant text."""
    recovered: list[dict[str, Any]] = []
    for call in extract_tool_calls_from_content(strip_model_tokens(content)):
        name = resolve_tool_name(call["name"])
        if not is_plausible_tool_name(name):
            continue
        if _arguments_contain_placeholder(call.get("arguments", {})):
            continue
        try:
            arguments = normalize_tool_arguments(name, call.get("arguments", {}))
        except ValueError:
            continue
        recovered.append({"name": name, "arguments": arguments})
    return recovered


def content_looks_like_simulated_tools(content: str) -> bool:
    """Return True when the assistant printed bracket or function-style pseudo tool calls."""
    if _extract_function_call_tool_calls_from_content(content):
        return True
    for line in content.splitlines():
        if _BRACKET_LINE_RE.match(line.strip()):
            parsed = parse_json_like(line.strip())
            if (
                isinstance(parsed, list)
                and parsed
                and isinstance(parsed[0], str)
                and is_plausible_tool_name(resolve_tool_name(parsed[0]))
            ):
                return True
    return False


def _is_placeholder(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    text = value.strip()
    if text.startswith("<") and text.endswith(">"):
        return True
    return text.lower() in {"uri", "...", "tbd", "todo", "none"}


def _arguments_contain_placeholder(arguments: dict[str, Any]) -> bool:
    return any(_is_placeholder(value) for value in arguments.values())


def _extract_bracket_tool_calls_from_content(content: str) -> list[dict[str, Any]]:
    """Parse lines like ["get_track_info", 0] or ["search_browser", "Wavetable"]."""
    calls: list[dict[str, Any]] = []
    for line in content.splitlines():
        line = line.strip()
        if not _BRACKET_LINE_RE.match(line):
            continue
        parsed = parse_json_like(line)
        if not isinstance(parsed, list) or not parsed:
            continue
        call = _bracket_list_to_tool_call(parsed)
        if call:
            calls.append(call)
    return calls


def _bracket_list_to_tool_call(items: list[Any]) -> dict[str, Any] | None:
    if not items or not isinstance(items[0], str):
        return None

    name = resolve_tool_name(items[0])
    if not is_plausible_tool_name(name):
        return None

    raw_args = items[1:]
    if any(_is_placeholder(value) for value in raw_args):
        return None

    param_names = _POSITIONAL_PARAM_ORDER.get(name)
    if param_names is None:
        return None

    if len(raw_args) < len(param_names):
        return None

    arguments = {
        param_names[index]: raw_args[index]
        for index in range(len(param_names))
    }
    return {"name": name, "arguments": arguments}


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


def _extract_function_call_tool_calls_from_content(content: str) -> list[dict[str, Any]]:
    """Parse standalone calls like add_notes_to_clip(0, 0, [{\"pitch\": 64, ...}])."""
    calls: list[dict[str, Any]] = []
    offset = 0
    for line in content.splitlines(keepends=True):
        stripped = line.lstrip()
        match = _FUNCTION_CALL_LINE_RE.match(stripped)
        if match:
            raw_name = match.group(1)
            name = resolve_tool_name(raw_name)
            if is_plausible_tool_name(name):
                args_start = offset + (len(line) - len(stripped)) + match.end()
                args_str = _extract_parenthesized_args(content, args_start)
                if args_str is not None:
                    call = _function_args_to_tool_call(name, args_str)
                    if call:
                        calls.append(call)
        offset += len(line)
    return calls


def _extract_parenthesized_args(content: str, start: int) -> str | None:
    """Return the argument string for a function call that opened before start."""
    depth = 1
    index = start
    while index < len(content) and depth > 0:
        char = content[index]
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        index += 1
    if depth != 0:
        return None
    return content[start : index - 1].strip()


def _split_top_level_args(args_str: str) -> list[str]:
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    for char in args_str:
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
        elif char == "," and depth == 0:
            part = "".join(current).strip()
            if part:
                parts.append(part)
            current = []
            continue
        current.append(char)
    tail = "".join(current).strip()
    if tail:
        parts.append(tail)
    return parts


def _function_args_to_tool_call(name: str, args_str: str) -> dict[str, Any] | None:
    raw_parts = _split_top_level_args(args_str)
    if not raw_parts:
        param_names = _POSITIONAL_PARAM_ORDER.get(name, [])
        if param_names:
            return None
        return {"name": name, "arguments": {}}

    values = [parse_json_like(part) for part in raw_parts]
    if any(_is_placeholder(value) for value in values):
        return None

    if name == "add_notes_to_clip" and len(values) >= 3:
        arguments: dict[str, Any] = {
            "track_index": values[0],
            "clip_index": values[1],
            "notes": values[2],
        }
        if len(values) >= 4:
            arguments["mode"] = values[3]
        return {"name": name, "arguments": arguments}

    param_names = _POSITIONAL_PARAM_ORDER.get(name)
    if param_names is None:
        return None
    if len(values) < len(param_names):
        return None

    return {
        "name": name,
        "arguments": {
            param_names[index]: values[index] for index in range(len(param_names))
        },
    }
