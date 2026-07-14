#!/usr/bin/env python3
"""Extract Ableton manual sections into knowledge/ markdown files."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUAL = ROOT / "knowledge" / "sources" / "ableton-live-12-manual.md"
OUT_DEVICES = ROOT / "knowledge" / "devices"
OUT_CONCEPTS = ROOT / "knowledge" / "concepts"

# Top-level manual sections to extract: title -> output slug
DEVICE_SECTIONS = {
    "28.2 Auto Filter": "auto-filter",
    "28.9 Compressor": "compressor",
    "28.15 EQ Eight": "eq-eight",
    "28.21 Glue Compressor": "glue-compressor",
    "28.11 Delay": "delay",
    "28.14 Echo": "echo",
    "28.23 Hybrid Reverb": "hybrid-reverb",
    "28.32 Reverb": "reverb",
    "28.40 Utility": "utility",
    "28.12 Drum Buss": "drum-buss",
    "28.34 Saturator": "saturator",
    "30.1 Analog": "analog",
    "30.9 Operator": "operator",
    "30.11 Simpler": "simpler",
    "30.13 Wavetable": "wavetable",
}

CONCEPT_SECTIONS = {
    "3.3 The Browser": "browser",
    "3.14 The Mixer": "mixer",
    "3.13 Scale Awareness": "scale-awareness",
    "7.2 Tracks and Scenes": "session-view",
}

SECTION_RE = re.compile(r"^(\d+\.\d+(?:\.\d+)?)\s+(.+)$")
TOP_LEVEL_RE = re.compile(r"^(\d+\.\d+)\s+(.+)$")


def _clean_chunk(lines: list[str], max_lines: int = 120) -> str:
    """Trim PDF noise and keep the most useful parameter descriptions."""
    cleaned: list[str] = []
    for line in lines[:max_lines]:
        stripped = line.strip()
        if not stripped:
            if cleaned and cleaned[-1] != "":
                cleaned.append("")
            continue
        if stripped.isdigit():
            continue
        if stripped.startswith("```"):
            continue
        if stripped in {"•", "◦"}:
            continue
        cleaned.append(stripped)
    while cleaned and cleaned[-1] == "":
        cleaned.pop()
    return "\n".join(cleaned)


def _find_section_starts(lines: list[str]) -> dict[str, int]:
    """Map '28.15 EQ Eight' titles to line indices (prefer body over TOC)."""
    hits: dict[str, int] = {}
    for index, line in enumerate(lines):
        match = TOP_LEVEL_RE.match(line.strip())
        if not match:
            continue
        title = f"{match.group(1)} {match.group(2)}"
        # Manual body starts around line 1900; prefer later occurrences.
        if title not in hits or index > 1500:
            hits[title] = index
    return hits


def _extract_section(lines: list[str], start: int, all_starts: list[int]) -> list[str]:
    next_starts = [pos for pos in all_starts if pos > start]
    end = next_starts[0] if next_starts else len(lines)
    return lines[start:end]


def extract_sections(
    sections: dict[str, str],
    output_dir: Path,
    lines: list[str],
    starts: dict[str, int],
    max_lines: int,
) -> dict[str, str]:
    """Write section chunks; return slug -> relative path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ordered_positions = sorted(starts.values())
    written: dict[str, str] = {}

    for title, slug in sections.items():
        start = starts.get(title)
        if start is None:
            print(f"WARN: section not found: {title}")
            continue
        chunk_lines = _extract_section(lines, start, ordered_positions)
        body = _clean_chunk(chunk_lines, max_lines=max_lines)
        if not body:
            print(f"WARN: empty chunk: {title}")
            continue
        path = output_dir / f"{slug}.md"
        path.write_text(f"# {title}\n\n{body}\n", encoding="utf-8")
        written[slug] = str(path.relative_to(ROOT / "knowledge"))
        print(f"OK: {path.name} ({len(body)} chars)")
    return written


def main() -> None:
    if not MANUAL.exists():
        raise SystemExit(f"Manual not found: {MANUAL}")

    lines = MANUAL.read_text(encoding="utf-8").splitlines()
    starts = _find_section_starts(lines)

    extract_sections(DEVICE_SECTIONS, OUT_DEVICES, lines, starts, max_lines=100)
    extract_sections(CONCEPT_SECTIONS, OUT_CONCEPTS, lines, starts, max_lines=80)

    manifest = {
        "source": str(MANUAL.relative_to(ROOT)),
        "device_sections": list(DEVICE_SECTIONS.keys()),
        "concept_sections": list(CONCEPT_SECTIONS.keys()),
    }
    manifest_path = ROOT / "knowledge" / "extraction-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {manifest_path}")


if __name__ == "__main__":
    main()
