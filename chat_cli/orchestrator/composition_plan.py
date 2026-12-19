"""Composition planning helpers for multi-step music production requests."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CompositionStep:
    """Single executable step in a composition plan."""

    order: int
    action: str
    details: str
    tool_hint: str | None = None


@dataclass
class CompositionPlan:
    """Structured plan the agent should follow before calling tools."""

    title: str
    bpm: float | None = None
    key: str | None = None
    genre: str | None = None
    steps: list[CompositionStep] = field(default_factory=list)

    def to_markdown(self) -> str:
        lines = [f"## Plan: {self.title}"]
        if self.bpm:
            lines.append(f"- BPM cible: {self.bpm}")
        if self.key:
            lines.append(f"- Tonalité: {self.key}")
        if self.genre:
            lines.append(f"- Genre: {self.genre}")
        lines.append("- Étapes:")
        for step in self.steps:
            hint = f" → {step.tool_hint}" if step.tool_hint else ""
            lines.append(f"  {step.order}. **{step.action}** — {step.details}{hint}")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "bpm": self.bpm,
            "key": self.key,
            "genre": self.genre,
            "steps": [
                {
                    "order": step.order,
                    "action": step.action,
                    "details": step.details,
                    "tool_hint": step.tool_hint,
                }
                for step in self.steps
            ],
        }


_COMPOSE_PATTERNS = (
    r"\b(compose|composition|crée|créer|cree|fais|fait|mets|mettre|ajoute|charge)\b.*\b(morceau|son|track|beat|drop|intro|setup|progression|accords?|notes?|wavetable|clip)\b",
    r"\b(accords?|notes?)\b.*\b(?:piste|track)\s*\d+",
    r"\b(drop|intro|break|build)\b.*\b(techno|house|pop|jazz|hip[\s-]?hop|trap)\b",
    r"\b(techno|house|pop|jazz|trap)\b.*\b(128|124|120|bpm|beat|accords?)\b",
    r"\b(progressions?|accords?)\b.*\b(pop|jazz|trap|majeur|mineur)\b",
    r"\bsetup\b.*\b(session|projet|project)\b",
)


def is_composition_request(user_prompt: str) -> bool:
    """Return True when the user likely wants a multi-step production workflow."""
    text = user_prompt.strip().lower()
    if not text:
        return False
    return any(re.search(pattern, text) for pattern in _COMPOSE_PATTERNS)


def _extract_bpm(text: str) -> float | None:
    match = re.search(r"\b(\d{2,3})\s*bpm\b", text, re.IGNORECASE)
    if match:
        return float(match.group(1))
    match = re.search(r"\b(12[0-8]|13[0-5])\b", text)
    if match:
        return float(match.group(1))
    return None


def _extract_genre(text: str) -> str | None:
    for genre in ("trap", "techno", "house", "pop", "jazz", "hip-hop", "hip hop", "ambient"):
        if genre in text:
            return genre.replace(" ", "-")
    return None


def _extract_track_index(text: str) -> int | None:
    """Parse explicit track references like 'piste 0' or 'track midi 2'."""
    match = re.search(
        r"\b(?:piste|track)\s*(?:midi\s*)?#?(\d+)\b",
        text,
        re.IGNORECASE,
    )
    if match:
        return int(match.group(1))
    return None


def _build_track_specific_steps(
    track_index: int,
    text: str,
    order_start: int,
) -> list[CompositionStep]:
    """Plan steps that reuse an existing track instead of create_midi_track."""
    steps: list[CompositionStep] = [
        CompositionStep(
            order_start,
            "Inspect",
            f"Vérifier la piste {track_index} (type, devices, slots)",
            "get_track_info",
        ),
    ]
    order = order_start + 1
    if "wavetable" in text:
        steps.append(
            CompositionStep(
                order,
                "Instrument",
                f"Charger Wavetable sur la piste {track_index} (instrument MIDI intégré)",
                "search_browser → load_instrument_or_effect",
            )
        )
        order += 1
    elif re.search(r"\b(synth|synthé|synthe|instrument|808|bass|basse)\b", text):
        steps.append(
            CompositionStep(
                order,
                "Instrument",
                f"Charger un instrument adapté sur la piste {track_index}",
                "search_browser → load_instrument_or_effect",
            )
        )
        order += 1

    if re.search(r"\b(accords?|notes?|mélodie|melodie|progression)\b", text):
        steps.append(
            CompositionStep(
                order,
                "MIDI",
                f"Créer un clip 4–16 mesures sur slot 0 et écrire les notes",
                "create_clip → add_notes_to_clip",
            )
        )
    return steps


def _extract_key(text: str) -> str | None:
    match = re.search(
        r"\b(do|ré|re|mi|fa|sol|la|si)\s*(majeur|mineur|maj|min)\b",
        text,
        re.IGNORECASE,
    )
    if match:
        return f"{match.group(1)} {match.group(2)}"
    match = re.search(r"\b([A-G])(?:\s?(major|minor|maj|min))?\b", text, re.IGNORECASE)
    if match:
        quality = match.group(2) or ""
        return f"{match.group(1)} {quality}".strip()
    return None


def build_composition_plan(user_prompt: str) -> CompositionPlan | None:
    """Build a heuristic composition plan from the user prompt."""
    if not is_composition_request(user_prompt):
        return None

    text = user_prompt.strip().lower()
    bpm = _extract_bpm(text)
    genre = _extract_genre(text) or "production"
    key = _extract_key(text)

    title = user_prompt.strip()[:80]
    steps: list[CompositionStep] = []
    track_index = _extract_track_index(text)

    if bpm:
        steps.append(
            CompositionStep(
                1,
                "Tempo",
                f"Régler le tempo à {bpm} BPM",
                "set_tempo",
            )
        )

    order = len(steps) + 1

    if track_index is not None:
        steps.extend(_build_track_specific_steps(track_index, text, order))
        return CompositionPlan(
            title=title,
            bpm=bpm,
            key=key,
            genre=genre,
            steps=steps,
        )

    if "trap" in text:
        steps.extend(
            [
                CompositionStep(
                    order,
                    "808",
                    "Créer piste MIDI basse/808, charger synthé, motif court",
                    "create_midi_track → search_browser → add_notes_to_clip",
                ),
                CompositionStep(
                    order + 1,
                    "Drums",
                    "Créer piste drums (kick, snare, hi-hats)",
                    "create_midi_track → load_drum_kit → add_notes_to_clip",
                ),
                CompositionStep(
                    order + 2,
                    "Accords",
                    "Créer piste accords avec progression trap 4–8 mesures",
                    "create_midi_track → load_instrument_or_effect → add_notes_to_clip",
                ),
            ]
        )
    elif "techno" in text or "drop" in text:
        steps.extend(
            [
                CompositionStep(
                    order,
                    "Drums",
                    "Créer piste MIDI drums, charger un kit, clip 4 mesures",
                    "create_midi_track → search_browser → create_clip",
                ),
                CompositionStep(
                    order + 1,
                    "Bass",
                    "Créer piste basse avec synthé, motif 4 mesures",
                    "create_midi_track → load_instrument_or_effect → add_notes_to_clip",
                ),
                CompositionStep(
                    order + 2,
                    "Lead",
                    "Créer piste lead/acid, mélodie ou riff 4 mesures",
                    "create_midi_track → add_notes_to_clip",
                ),
                CompositionStep(
                    order + 3,
                    "Scène",
                    "Nommer la scène 'Drop' et la lancer",
                    "set_scene_name → fire_scene",
                ),
            ]
        )
    elif "pop" in text or ("progression" in text and "accord" in text):
        steps.extend(
            [
                CompositionStep(
                    order,
                    "Harmonie",
                    "Créer piste accords/piano avec progression 4 mesures",
                    "create_midi_track → create_clip → add_notes_to_clip",
                ),
                CompositionStep(
                    order + 1,
                    "Basse",
                    "Ajouter basse suivant la progression",
                    "create_midi_track → add_notes_to_clip",
                ),
            ]
        )
    else:
        steps.append(
            CompositionStep(
                order,
                "Structure",
                "Créer les pistes nécessaires, clips Session 4 mesures, puis lancer une scène",
                "get_session_snapshot → create_midi_track → fire_scene",
            )
        )

    return CompositionPlan(
        title=title,
        bpm=bpm,
        key=key,
        genre=genre,
        steps=steps,
    )


def format_plan_for_system_prompt(plan: CompositionPlan) -> str:
    """Return plan instructions appended to the system prompt."""
    payload = json.dumps(plan.to_dict(), ensure_ascii=False, indent=2)
    return (
        "Composition plan (execute in order; refresh with get_session_snapshot between major steps):\n"
        f"{plan.to_markdown()}\n\n"
        f"Plan JSON:\n{payload}"
    )
