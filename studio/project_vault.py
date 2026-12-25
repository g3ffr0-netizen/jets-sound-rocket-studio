"""Portable Studio Project Vault (.rocket.json) for multi-track album sessions and iPhone Files backup."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from studio.beat_engine import DRUM_PRESETS, KEY_ROOT_MIDI, KIT_VOICINGS, MELODY_PRESETS
from studio.lyric_engine import SONG_SECTIONS

SCHEMA_VERSION = "3.0"


def build_project_snapshot(
    *,
    title: str,
    drum_dna: str,
    melody_dna: str,
    kit_voicing: str,
    key_name: str,
    bpm: int,
    sections: dict[str, str],
) -> dict[str, Any]:
    """Create a validated JSON-serializable studio track snapshot."""
    clean_sections = {sec: str(sections.get(sec, "") or "") for sec in SONG_SECTIONS}
    return {
        "schema": "jets-sound-rocket-project",
        "version": SCHEMA_VERSION,
        "saved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "title": (title or "Untitled Sound Rocket Track").strip(),
        "drum_dna": drum_dna if drum_dna in DRUM_PRESETS else "Aussie / UK Drill",
        "melody_dna": melody_dna if melody_dna in MELODY_PRESETS else "Dark Operatic Strings",
        "kit_voicing": kit_voicing if kit_voicing in KIT_VOICINGS else "Heavy 808 Studio",
        "key_name": key_name if key_name in KEY_ROOT_MIDI else "C Minor",
        "bpm": max(65, min(165, int(bpm))),
        "sections": clean_sections,
    }


def export_project_json(snapshot: dict[str, Any]) -> str:
    """Serialize a studio project snapshot to clean formatted JSON."""
    return json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n"


def import_project_json(raw_text: str) -> dict[str, Any]:
    """Parse and sanitize an uploaded .rocket.json project file safely."""
    data = json.loads(raw_text)
    if not isinstance(data, dict):
        raise ValueError("Project file must be a JSON object.")
    raw_sections = data.get("sections")
    if not isinstance(raw_sections, dict):
        raw_sections = {}
    return build_project_snapshot(
        title=str(data.get("title") or "Imported Track"),
        drum_dna=str(data.get("drum_dna") or "Aussie / UK Drill"),
        melody_dna=str(data.get("melody_dna") or "Dark Operatic Strings"),
        kit_voicing=str(data.get("kit_voicing") or "Heavy 808 Studio"),
        key_name=str(data.get("key_name") or "C Minor"),
        bpm=int(data.get("bpm") or 140),
        sections=raw_sections,
    )
