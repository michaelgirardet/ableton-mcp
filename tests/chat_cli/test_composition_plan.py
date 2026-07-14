"""Tests for composition planning."""

from chat_cli.orchestrator.composition_plan import (
    build_composition_plan,
    format_plan_for_system_prompt,
    is_composition_request,
)


def test_is_composition_request_detects_techno_drop() -> None:
    assert is_composition_request("Crée un drop techno 128 BPM")


def test_is_composition_request_ignores_simple_read() -> None:
    assert not is_composition_request("Quel est le tempo actuel ?")


def test_build_composition_plan_techno_has_steps() -> None:
    plan = build_composition_plan("Crée un drop techno 4 mesures à 128 BPM")
    assert plan is not None
    assert plan.bpm == 128.0
    assert plan.genre == "techno"
    assert len(plan.steps) >= 3
    assert any(step.action == "Drums" for step in plan.steps)


def test_build_composition_plan_pop_progression() -> None:
    plan = build_composition_plan("Fais une progression pop en Do majeur")
    assert plan is not None
    assert any(step.action == "Harmonie" for step in plan.steps)


def test_build_composition_plan_explicit_track_skips_create() -> None:
    plan = build_composition_plan("Mets 4 accords trap sur la piste midi 0")
    assert plan is not None
    assert any(step.action == "Inspect" for step in plan.steps)
    assert "piste 0" in plan.steps[0].details.lower()
    hints = " ".join(step.tool_hint or "" for step in plan.steps)
    assert "create_midi_track" not in hints


def test_build_composition_plan_trap_has_808() -> None:
    plan = build_composition_plan("Compose un beat trap 140 BPM")
    assert plan is not None
    assert plan.genre == "trap"
    assert any(step.action == "808" for step in plan.steps)


def test_format_plan_for_system_prompt_includes_json() -> None:
    plan = build_composition_plan("Crée un drop techno 128 BPM")
    assert plan is not None
    text = format_plan_for_system_prompt(plan)
    assert "Composition plan" in text
    assert "Drums" in text
    assert '"bpm": 128.0' in text
