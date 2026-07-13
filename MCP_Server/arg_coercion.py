"""Coerce tool arguments before Ableton commands (local LLM compatibility)."""

import ast
import json
from typing import Any


def parse_json_like(value: Any) -> Any:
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


def coerce_notes_argument(notes: Any) -> list[dict[str, Any]]:
    parsed = parse_json_like(notes)
    if not isinstance(parsed, list):
        raise ValueError("'notes' must be a list of note objects")

    coerced: list[dict[str, Any]] = []
    for note in parsed:
        if not isinstance(note, dict):
            raise ValueError("Each note must be an object")
        item = dict(note)
        if "pitch" not in item and "note" in item:
            item["pitch"] = item.pop("note")
        coerced.append(item)
    return coerced
