"""Tests for Ableton knowledge retrieval."""

import json
from pathlib import Path

from chat_cli.knowledge.retriever import (
    extract_session_devices,
    format_track_devices_for_ui,
    list_suggestions,
    retrieve_knowledge_context,
)


def test_extract_session_devices_from_snapshot():
    snapshot = {
        "tracks": [
            {
                "index": 0,
                "name": "Bass",
                "devices": [
                    {"index": 0, "name": "EQ Eight", "class_name": "Eq8", "type": "audio_effect"},
                ],
            }
        ]
    }
    devices = extract_session_devices(snapshot)
    assert len(devices) == 1
    assert devices[0]["class_name"] == "Eq8"
    assert devices[0]["track_name"] == "Bass"


def test_retrieve_knowledge_context_includes_session_device():
    snapshot = {
        "tracks": [
            {
                "index": 0,
                "name": "Bass",
                "devices": [
                    {"index": 0, "name": "EQ Eight", "class_name": "Eq8", "type": "audio_effect"},
                ],
            }
        ]
    }
    context = retrieve_knowledge_context("baisse le volume", snapshot)
    assert "EQ Eight" in context
    assert "get_device_parameters" in context


def test_retrieve_knowledge_context_matches_prompt_keywords():
    context = retrieve_knowledge_context("ajoute de la reverb et compresse la voix")
    assert "Reverb" in context or "Compressor" in context


def test_list_suggestions_returns_recipes():
    suggestions = list_suggestions(limit=3)
    assert len(suggestions) == 3
    assert "label" in suggestions[0]
    assert "prompt" in suggestions[0]


def test_format_track_devices_for_ui_includes_hints():
    snapshot = {
        "tracks": [
            {
                "index": 1,
                "name": "Drums",
                "devices": [
                    {"index": 0, "name": "Drum Rack", "class_name": "DrumGroup", "type": "instrument"},
                ],
            }
        ]
    }
    rows = format_track_devices_for_ui(snapshot)
    assert rows[0]["name"] == "Drums"
    assert rows[0]["devices"][0]["name"] == "Drum Rack"


def test_list_suggestions_filters_compose_mode() -> None:
    suggestions = list_suggestions(mode="compose", limit=10)
    labels = [item["label"] for item in suggestions]
    assert "Drop techno 128" in labels or "Progression pop Do majeur" in labels


def test_retrieve_knowledge_includes_recipe_doc() -> None:
    context = retrieve_knowledge_context("drop techno 128", mode="compose")
    assert "techno" in context.lower() or "Recipe" in context


def test_knowledge_index_exists() -> None:
    index_path = Path(__file__).resolve().parents[2] / "knowledge" / "index.json"
    data = json.loads(index_path.read_text(encoding="utf-8"))
    assert "Eq8" in data["devices"]
    assert len(data["recipes"]) >= 4
    assert "recipe_docs" in data


def test_public_knowledge_excludes_copyrighted_manual() -> None:
    knowledge_root = Path(__file__).resolve().parents[2] / "knowledge"
    public_docs = list((knowledge_root / "devices").glob("*.md")) + list(
        (knowledge_root / "concepts").glob("*.md")
    )
    assert public_docs
    forbidden_snippets = (
        "The Reverb Effect",
        "The EQ Eight Effect",
        "Reference Manual by",
    )
    for path in public_docs:
        text = path.read_text(encoding="utf-8")
        for snippet in forbidden_snippets:
            assert snippet not in text, f"{path.name} still contains copyrighted manual text"
    assert not (knowledge_root / "extraction-manifest.json").exists()
