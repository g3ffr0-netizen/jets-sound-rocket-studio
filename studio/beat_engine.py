"""Genre-DNA Web Audio Beat Lab v3: 3 Studio Kit Voicings, Layered Percussion, 808 Grit, Drop FX & 8-Bar WAV Bounce."""

from __future__ import annotations

import json
from typing import Any

KIT_VOICINGS: dict[str, dict[str, Any]] = {
    "Heavy 808 Studio": {
        "kick_click": 0.42,
        "kick_decay": 0.36,
        "clap_layer": 0.55,
        "hat_bright": 7400,
        "room_wet": 0.14,
        "description": "Punchy modern club kick transient, layered clap+snare crack, crisp metallic 808 hats.",
    },
    "Dusty Vinyl Crate": {
        "kick_click": 0.20,
        "kick_decay": 0.28,
        "clap_layer": 0.22,
        "hat_bright": 5200,
        "room_wet": 0.22,
        "description": "Warm MPC-style mid-punch drums with rolled-off vintage highs and tight studio room air.",
    },
    "Opera Hall Stage": {
        "kick_click": 0.34,
        "kick_decay": 0.44,
        "clap_layer": 0.48,
        "hat_bright": 6800,
        "room_wet": 0.34,
        "description": "Widescreen cinematic drum impact with deep stage sub and grand concert hall reflections.",
    },
}

DRUM_PRESETS: dict[str, dict[str, Any]] = {
    "Aussie / UK Drill": {
        "bpm": 142,
        "swing": 12,
        "triplet_hats": True,
        "grit": 52,
        "kit": "Heavy 808 Studio",
        "description": "Sliding 142 BPM drill pocket with delayed snare hits and crisp hat skips.",
        "kick":  [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "hat":   [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0],
    },
    "Sydney / Melb Grime 140": {
        "bpm": 140,
        "swing": 8,
        "triplet_hats": True,
        "grit": 64,
        "kit": "Heavy 808 Studio",
        "description": "Aggressive 140 BPM skippy grime pocket built for fast double-time bars.",
        "kick":  [1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1],
    },
    "Trap 808": {
        "bpm": 140,
        "swing": 5,
        "triplet_hats": True,
        "grit": 58,
        "kit": "Heavy 808 Studio",
        "description": "Hard-hitting 140 BPM trap bounce with snare on 3 and rapid hi-hat rolls.",
        "kick":  [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1],
    },
    "Dark Opera-Rap": {
        "bpm": 95,
        "swing": 8,
        "triplet_hats": False,
        "grit": 44,
        "kit": "Opera Hall Stage",
        "description": "Widescreen 95 BPM cinematic drums with heavy stage impact and dramatic space.",
        "kick":  [1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1],
    },
    "West Coast G-Funk": {
        "bpm": 94,
        "swing": 18,
        "triplet_hats": False,
        "grit": 36,
        "kit": "Heavy 808 Studio",
        "description": "Cruising 94 BPM West Coast bounce with snappy claps and deep low-end knock.",
        "kick":  [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0],
    },
    "90s Boom Bap": {
        "bpm": 90,
        "swing": 24,
        "triplet_hats": False,
        "grit": 32,
        "kit": "Dusty Vinyl Crate",
        "description": "Head-nod 90 BPM classic hip-hop swing with punchy kick and crisp crack.",
        "kick":  [1, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1],
    },
    "Lo-Fi Chill": {
        "bpm": 78,
        "swing": 28,
        "triplet_hats": False,
        "grit": 20,
        "kit": "Dusty Vinyl Crate",
        "description": "Laid-back 78 BPM late-night groove built for storytelling and smooth flows.",
        "kick":  [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1],
        "hat":   [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0],
    },
    "Country-Trap / Outlaw": {
        "bpm": 88,
        "swing": 16,
        "triplet_hats": True,
        "grit": 46,
        "kit": "Heavy 808 Studio",
        "description": "Boot-stomping 88 BPM outlaw country-rap groove with heavy 808 knock and trap hat rolls.",
        "kick":  [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1],
    },
}

MELODY_PRESETS: dict[str, dict[str, Any]] = {
    "Dark Operatic Strings": {
        "voice": "strings",
        "description": "Wide cinematic minor string swells built for grand, hard-hitting verses.",
        "bass":  [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "chord": [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
        "bass_notes":  [0, 0, 0, 0, 0, 0, 3, 0, -4, 0, 0, 0, 0, 0, -5, 0],
        "chord_roots": [0, 0, 0, 0, 0, 0, 0, 0, -4, 0, 0, 0, -5, 0, 0, 0],
    },
    "Country Banjo / Twang": {
        "voice": "banjo",
        "description": "Plucked acoustic banjo & outlaw guitar twang riff built to smash over 808s.",
        "bass":  [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "chord": [1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0],
        "bass_notes":  [0, 0, 0, 0, 0, 0, 3, 0, 5, 0, 0, 0, 0, 0, 7, 0],
        "chord_roots": [0, 0, 3, 0, 5, 0, 7, 5, 3, 0, 5, 0, 7, 0, 10, 0],
    },
    "Moody Piano": {
        "voice": "piano",
        "description": "Harmonic acoustic-style minor piano stabs leaving clean pocket room for rapid bars.",
        "bass":  [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0],
        "chord": [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "bass_notes":  [0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, -4, 0, 0, 0, 0],
        "chord_roots": [0, 0, 0, 3, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, -4, 0],
    },
    "Sub-808 Glide": {
        "voice": "glide",
        "description": "Heavy pitch-bending sub 808 slides with sparse dark bell accents.",
        "bass":  [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1],
        "chord": [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        "bass_notes":  [0, 0, 0, 0, 0, 0, 12, 0, 0, 0, 3, 0, 0, 7, 0, 1],
        "chord_roots": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
    },
    "G-Funk High Whistle": {
        "voice": "gfunk",
        "description": "Signature West Coast high portamento synth whistle over a rolling funk sub.",
        "bass":  [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0],
        "chord": [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "bass_notes":  [0, 0, 0, 3, 0, 0, 5, 0, 0, 0, 7, 0, 0, 5, 0, 0],
        "chord_roots": [0, 0, 0, 0, 0, 0, 3, 0, 5, 0, 0, 0, 0, 0, 7, 0],
    },
    "Warm Synth Pad": {
        "voice": "pad",
        "description": "Lush atmospheric chords tailored for melodic hooks and late-night sessions.",
        "bass":  [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
        "chord": [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
        "bass_notes":  [0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0],
        "chord_roots": [0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0],
    },
}

KEY_ROOT_MIDI: dict[str, int] = {
    "C Minor": 48,
    "D Minor": 50,
    "F Minor": 53,
    "G Minor": 55,
    "A Minor": 45,
}


from studio.billing import FREE_DRUM_PRESETS, FREE_KIT_VOICINGS, FREE_MELODY_PRESETS


def _safe_json_for_script(payload: Any) -> str:
    return json.dumps(payload).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def beat_studio_html(
    *,
    default_drum: str = "Aussie / UK Drill",
    default_melody: str = "Dark Operatic Strings",
    default_key: str = "C Minor",
    default_kit: str = "Heavy 808 Studio",
    default_bpm: int | None = None,
    teleprompter_text: str = "",
    compact: bool = False,
    is_pro: bool = True,
) -> str:
    """Return a zero-CDN Web Audio Beat Mixer v3 (iPhone-ready, Free vs Rocket Pro aware)."""
    active_drums = DRUM_PRESETS if is_pro else {k: DRUM_PRESETS[k] for k in FREE_DRUM_PRESETS if k in DRUM_PRESETS}
    active_melodies = MELODY_PRESETS if is_pro else {k: MELODY_PRESETS[k] for k in FREE_MELODY_PRESETS if k in MELODY_PRESETS}
    active_kits = KIT_VOICINGS if is_pro else {k: KIT_VOICINGS[k] for k in FREE_KIT_VOICINGS if k in KIT_VOICINGS}

    drum_choice = default_drum if default_drum in active_drums else next(iter(active_drums))
    melody_choice = default_melody if default_melody in active_melodies else next(iter(active_melodies))
    key_choice = default_key if default_key in KEY_ROOT_MIDI else "C Minor"
    kit_choice = default_kit if default_kit in active_kits else next(iter(active_kits))
    bpm_choice = int(default_bpm) if default_bpm is not None else int(active_drums[drum_choice]["bpm"])
    bpm_choice = max(65, min(165, bpm_choice))

    config = {
        "drums": active_drums,
        "melodies": active_melodies,
        "keys": KEY_ROOT_MIDI,
        "kits": active_kits,
        "defaultDrum": drum_choice,
        "defaultMelody": melody_choice,
        "defaultKey": key_choice,
        "defaultKit": kit_choice,
        "defaultBpm": bpm_choice,
        "isPro": bool(is_pro),
        "teleprompterText": teleprompter_text or (
            "Drop your bars in Bars & Song Builder\n"
            "Hit 'Send to Booth Teleprompter'\n"
            "Press Play + Count-In and lock into the pocket\n"
            "One beat, one verse, zero distractions"
        ),
        "compact": bool(compact),
    }
    config_json = _safe_json_for_script(config)

    bounce_label = "Export 8-Bar Beat (.WAV)" if is_pro else "🔒 8-Bar .WAV Export (Rocket Pro)"
    bounce_disabled = "" if is_pro else "disabled"
    breakdown_select_html = (
        """<select id="breakdownSelect" class="perf-select" aria-label="Breakdown style">
          <option value="strip" selected>Breakdown: Strip to Melody + 808</option>
          <option value="halftime">Breakdown: Half-Time Heavy Drop</option>
          <option value="snare_build">Breakdown: Snare Riser Build</option>
          <option value="acapella">Breakdown: Acapella Punchline Stop</option>
        </select>"""
        if is_pro
        else """<select id="breakdownSelect" class="perf-select" disabled aria-label="Breakdown style">
          <option value="strip" selected>🔒 Breakdown Styles (Rocket Pro)</option>
        </select>"""
    )

    perf_and_seq = "" if compact else f"""
      <div class="perf-row">
        <span class="perf-title">LIVE FX:</span>
        {breakdown_select_html}
        <button id="btnDropDrums" class="perf-btn" type="button">TRIGGER BREAKDOWN</button>
        <button id="btnUnderwater" class="perf-btn" type="button">DARK FILTER</button>
        <button id="btnReload" class="perf-btn perf-reload" type="button">RELOAD BAR 1</button>
        <button id="btnBounceBeat" class="perf-btn perf-wav" type="button" {bounce_disabled}>{bounce_label}</button>
      </div>

      <div class="perf-row">
        <span class="perf-title">DJ SFX:</span>
        <button id="btnDjCowbell" class="perf-btn sfx-cowbell" type="button">🔔 808 COWBELL</button>
        <button id="btnDjHorn" class="perf-btn sfx-horn" type="button">📣 DJ AIRHORN</button>
        <button id="btnDjSiren" class="perf-btn sfx-siren" type="button">🚨 DRILL / DUB SIREN</button>
        <button id="btnDjScratch" class="perf-btn sfx-scratch" type="button">💿 VINYL SCRATCH</button>
      </div>

      <div class="seq-wrap">
        <div class="seq-head">
          <span>16-Step Sequencer (tap pads · swipe sideways on phone)</span>
          <div class="seq-actions">
            <button id="btnFill" class="mini-btn" type="button">Randomize Fill</button>
            <button id="btnReset" class="mini-btn" type="button">Reset DNA</button>
            <button id="btnClear" class="mini-btn" type="button">Clear Pads</button>
          </div>
        </div>
        <div id="grid" class="grid"></div>
      </div>
    """

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<style>
  :root {{
    --bg: #0b0e14;
    --panel: #141923;
    --panel2: #1b2230;
    --border: #283246;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --accent: #7c3aed;
    --accent2: #f97316;
    --cyan: #06b6d4;
    --green: #10b981;
    --pink: #ec4899;
  }}
  * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
  body {{
    margin: 0;
    padding: 10px;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    touch-action: manipulation;
  }}
  .deck {{
    background: linear-gradient(180deg, #151b27 0%, #0f141e 100%);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }}
  .top-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: flex-end;
    justify-content: space-between;
  }}
  .controls {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: flex-end;
    flex: 1;
  }}
  .field {{
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 132px;
    flex: 1;
  }}
  .field label {{
    font-size: 11px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--muted);
    font-weight: 600;
  }}
  select, input[type="range"] {{ width: 100%; }}
  select {{
    background: var(--panel2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 13px;
    font-weight: 600;
  }}
  .transport {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .btn {{
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--text);
    border-radius: 10px;
    padding: 10px 15px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
    transition: transform 0.08s ease;
  }}
  .btn:active {{ transform: scale(0.97); }}
  .btn-play {{
    background: linear-gradient(135deg, var(--accent), #6d28d9);
    border-color: #8b5cf6;
    min-width: 116px;
  }}
  .btn-play.playing {{
    background: linear-gradient(135deg, #dc2626, #b91c1c);
    border-color: #ef4444;
  }}
  .btn-count {{
    background: linear-gradient(135deg, #c2410c, #ea580c);
    border-color: #fb923c;
  }}
  .sfx-cowbell {{ background: linear-gradient(135deg, #eab308, #ca8a04); border-color: #fef08a; color: #110d17; }}
  .sfx-horn {{ background: linear-gradient(135deg, #ec4899, #be185d); border-color: #fbcfe8; color: #fff; }}
  .sfx-siren {{ background: linear-gradient(135deg, #ef4444, #991b1b); border-color: #fca5a5; color: #fff; }}
  .sfx-scratch {{ background: linear-gradient(135deg, #06b6d4, #0e7490); border-color: #a5f3fc; color: #082f49; }}
  .pill-toggle {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--panel2);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 7px 11px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    user-select: none;
  }}
  .pill-toggle input {{ accent-color: var(--accent2); }}
  .sliders-row {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
    gap: 10px;
    background: rgba(11, 14, 20, 0.55);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 12px;
  }}
  .slider-box {{ display: flex; flex-direction: column; gap: 4px; }}
  .slider-meta {{
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--muted);
  }}
  .slider-meta strong {{ color: var(--text); }}
  .viz-row {{
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 10px;
    align-items: center;
  }}
  canvas#viz {{
    width: 100%;
    height: 74px;
    background: #07090e;
    border: 1px solid var(--border);
    border-radius: 10px;
    display: block;
  }}
  .status-badge {{
    background: var(--panel2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 9px 13px;
    min-width: 122px;
    text-align: center;
  }}
  .status-badge .big {{
    font-size: 19px;
    font-weight: 800;
    color: var(--accent2);
    font-variant-numeric: tabular-nums;
  }}
  .status-badge .sub {{
    font-size: 11px;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }}
  .perf-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    background: rgba(124, 58, 237, 0.08);
    border: 1px solid rgba(124, 58, 237, 0.28);
    border-radius: 10px;
    padding: 8px 10px;
  }}
  .perf-title {{
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.07em;
    color: #c4b5fd;
    margin-right: 4px;
  }}
  .perf-btn {{
    background: #171e2d;
    border: 1px solid #334155;
    color: var(--text);
    border-radius: 8px;
    padding: 7px 11px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }}
  .perf-select {{
    width: auto;
    min-width: 195px;
    background: #171e2d;
    border: 1px solid #334155;
    color: var(--text);
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 700;
  }}
  .perf-select:disabled {{ opacity: 0.6; cursor: not-allowed; }}
  .perf-btn.active {{
    background: linear-gradient(135deg, #ea580c, #c2410c);
    border-color: #fb923c;
    color: #fff;
  }}
  .perf-reload {{ border-color: #06b6d4; color: #bae6fd; }}
  .perf-wav {{
    margin-left: auto;
    background: linear-gradient(135deg, #059669, #047857);
    border-color: #34d399;
    color: #fff;
  }}
  .perf-wav:disabled {{
    opacity: 0.55;
    cursor: not-allowed;
    background: #1f2937;
    border-color: #374151;
  }}
  @media (max-width: 640px) {{
    body {{ padding: 4px; }}
    .deck {{ padding: 10px; }}
    .field {{ min-width: 45%; }}
    .transport {{ width: 100%; }}
    .transport .btn {{ flex: 1; text-align: center; padding: 10px 10px; }}
    .perf-wav {{ margin-left: 0; width: 100%; text-align: center; }}
    .perf-select {{ width: 100%; }}
  }}
  .seq-wrap {{ display: flex; flex-direction: column; gap: 8px; }}
  .seq-head {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: var(--muted);
  }}
  .seq-actions {{ display: flex; gap: 6px; align-items: center; }}
  .mini-btn {{
    background: var(--panel2);
    border: 1px solid var(--border);
    color: var(--text);
    border-radius: 7px;
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
  }}
  .grid {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    padding-bottom: 4px;
  }}
  .track-row {{
    display: grid;
    grid-template-columns: 118px repeat(16, minmax(22px, 1fr));
    gap: 4px;
    align-items: center;
    min-width: 560px;
  }}
  .track-label {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding-right: 4px;
  }}
  .mute-btn {{
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--muted);
    border-radius: 5px;
    padding: 2px 6px;
    font-size: 10px;
    cursor: pointer;
  }}
  .mute-btn.muted {{
    background: #7f1d1d;
    border-color: #ef4444;
    color: #fff;
  }}
  .pad {{
    height: 34px;
    border-radius: 6px;
    border: 1px solid #263144;
    background: #131926;
    cursor: pointer;
    touch-action: manipulation;
    transition: background 0.08s ease, transform 0.06s ease;
  }}
  .pad.beat-start {{ border-left: 2px solid #475569; }}
  .pad.active.t-kick  {{ background: #f97316; border-color: #fdba74; }}
  .pad.active.t-snare {{ background: #ec4899; border-color: #f9a8d4; }}
  .pad.active.t-hat   {{ background: #06b6d4; border-color: #67e8f9; }}
  .pad.active.t-bass  {{ background: #7c3aed; border-color: #c4b5fd; }}
  .pad.active.t-chord {{ background: #10b981; border-color: #6ee7b7; }}
  .pad.current {{
    box-shadow: 0 0 0 2px #ffffff;
    transform: translateY(-1px);
  }}
  .tele-box {{
    background: #090c12;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .tele-bar {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: var(--muted);
  }}
  .beat-dots {{ display: inline-flex; gap: 5px; align-items: center; }}
  .bdot {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #1f2937;
    transition: background 0.07s ease, transform 0.07s ease;
  }}
  .bdot.lit {{
    background: var(--accent2);
    transform: scale(1.25);
    box-shadow: 0 0 8px rgba(249, 115, 22, 0.8);
  }}
  .tele-screen {{
    height: 124px;
    overflow-y: auto;
    padding: 10px 12px;
    background: #06080d;
    border: 1px solid #1e2636;
    border-radius: 8px;
    line-height: 1.75;
    font-size: 16px;
    font-weight: 600;
    color: #f8fafc;
    white-space: pre-wrap;
  }}
  .tele-line {{ padding: 2px 6px; border-radius: 5px; transition: background 0.15s ease; }}
  .tele-line.now {{
    background: rgba(124, 58, 237, 0.30);
    border-left: 3px solid var(--accent2);
  }}
</style>
</head>
<body>
<div class="deck">
  <div class="top-row">
    <div class="controls">
      <div class="field">
        <label for="drumSelect">Drum DNA</label>
        <select id="drumSelect"></select>
      </div>
      <div class="field">
        <label for="melodySelect">Melody / Bass DNA</label>
        <select id="melodySelect"></select>
      </div>
      <div class="field">
        <label for="kitSelect">Studio Kit Voicing</label>
        <select id="kitSelect"></select>
      </div>
      <div class="field" style="max-width:124px;">
        <label for="keySelect">Key</label>
        <select id="keySelect"></select>
      </div>
    </div>
    <div class="transport">
      <button id="btnCountIn" class="btn btn-count" type="button">4-Beat Count-In</button>
      <button id="btnPlay" class="btn btn-play" type="button">Play Beat</button>
      <label class="pill-toggle">
        <input id="chkTriplet" type="checkbox" />
        <span>Hat Rolls</span>
      </label>
    </div>
  </div>

  <div class="sliders-row">
    <div class="slider-box" title="Speed of the beat in Beats Per Minute (78-95 = chill/country/boom bap, 140+ = fast drill/trap)">
      <div class="slider-meta"><span>Tempo (BPM) ⓘ</span><strong id="bpmVal">142</strong></div>
      <input id="bpmSlider" type="range" min="65" max="165" value="142" />
    </div>
    <div class="slider-box" title="Adds warm harmonic saturation so the 808 sub bass thumps clearly on small iPhone speakers">
      <div class="slider-meta"><span>808 Grit (Phone Punch) ⓘ</span><strong id="gritVal">52%</strong></div>
      <input id="gritSlider" type="range" min="0" max="100" value="52" />
    </div>
    <div class="slider-box" title="Delays off-beat steps slightly for a human head-nod bounce instead of stiff robotic timing">
      <div class="slider-meta"><span>Swing Pocket ⓘ</span><strong id="swingVal">12%</strong></div>
      <input id="swingSlider" type="range" min="0" max="35" value="12" />
    </div>
    <div class="slider-box" title="Overall output loudness of the beat synthesizer">
      <div class="slider-meta"><span>Master Volume ⓘ</span><strong id="volVal">82%</strong></div>
      <input id="volSlider" type="range" min="10" max="100" value="82" />
    </div>
  </div>

  <div class="viz-row">
    <canvas id="viz" width="760" height="74"></canvas>
    <div class="status-badge">
      <div id="stepReadout" class="big">READY</div>
      <div id="dnaReadout" class="sub">Bar 1 · Beat 1</div>
    </div>
  </div>

  {perf_and_seq}

  <div class="tele-box">
    <div class="tele-bar">
      <span style="display:inline-flex;align-items:center;gap:10px;">
        <strong>BPM Teleprompter</strong>
        <span class="beat-dots" aria-label="Visual beat pulse">
          <span class="bdot" id="bd0"></span>
          <span class="bdot" id="bd1"></span>
          <span class="bdot" id="bd2"></span>
          <span class="bdot" id="bd3"></span>
        </span>
      </span>
      <div class="seq-actions">
        <label class="pill-toggle" style="padding:4px 9px;">
          <input id="chkTeleSync" type="checkbox" checked />
          <span>Auto-Scroll</span>
        </label>
        <button id="btnTeleReset" class="mini-btn" type="button">Top</button>
        <button id="btnFontUp" class="mini-btn" type="button">A+</button>
        <button id="btnFontDown" class="mini-btn" type="button">A-</button>
      </div>
    </div>
    <div id="teleScreen" class="tele-screen"></div>
  </div>
</div>

<script>
const CFG = {config_json};

const TRACKS = [
  {{ id: "kick",  label: "KICK",    cls: "t-kick" }},
  {{ id: "snare", label: "SNARE",   cls: "t-snare" }},
  {{ id: "hat",   label: "HI-HAT",  cls: "t-hat" }},
  {{ id: "bass",  label: "808 SUB", cls: "t-bass" }},
  {{ id: "chord", label: "MELODY",  cls: "t-chord" }},
];

let audioCtx = null;
let masterGain = null;
let roomBus = null;
let roomWetGain = null;
let masterFilter = null;
let analyser = null;
let noiseBuffer = null;

let isPlaying = false;
let countInRemaining = 0;
let currentStep = 0;
let barCount = 0;
let nextNoteTime = 0;
let timerId = null;

let bpm = CFG.defaultBpm;
let grit = 52;
let swing = 12;
let masterVol = 0.82;
let tripletHats = true;
let dropDrumsActive = false;
let breakdownMode = "strip";
let underwaterActive = false;
let activeKey = CFG.defaultKey;
let activeDrum = CFG.defaultDrum;
let activeMelody = CFG.defaultMelody;
let activeKit = CFG.defaultKit;
let teleFontSize = 16;

let state = {{
  kick: [], snare: [], hat: [], bass: [], chord: [],
  bass_notes: [], chord_roots: [], voice: "strings",
  muted: {{ kick: false, snare: false, hat: false, bass: false, chord: false }}
}};

const drumSel = document.getElementById("drumSelect");
const melodySel = document.getElementById("melodySelect");
const kitSel = document.getElementById("kitSelect");
const keySel = document.getElementById("keySelect");
const bpmSlider = document.getElementById("bpmSlider");
const bpmVal = document.getElementById("bpmVal");
const gritSlider = document.getElementById("gritSlider");
const gritVal = document.getElementById("gritVal");
const swingSlider = document.getElementById("swingSlider");
const swingVal = document.getElementById("swingVal");
const volSlider = document.getElementById("volSlider");
const volVal = document.getElementById("volVal");
const chkTriplet = document.getElementById("chkTriplet");
const btnPlay = document.getElementById("btnPlay");
const btnCountIn = document.getElementById("btnCountIn");
const stepReadout = document.getElementById("stepReadout");
const dnaReadout = document.getElementById("dnaReadout");
const gridEl = document.getElementById("grid");
const teleScreen = document.getElementById("teleScreen");
const chkTeleSync = document.getElementById("chkTeleSync");
const canvas = document.getElementById("viz");
const ctx2d = canvas.getContext("2d");
const bdots = [0, 1, 2, 3].map(i => document.getElementById("bd" + i));

let teleLines = [];

function currentKit() {{
  return CFG.kits[activeKit] || CFG.kits["Heavy 808 Studio"];
}}

function initSelects() {{
  Object.keys(CFG.drums).forEach(k => {{
    const o = document.createElement("option"); o.value = k; o.textContent = k;
    if (k === activeDrum) o.selected = true;
    drumSel.appendChild(o);
  }});
  Object.keys(CFG.melodies).forEach(k => {{
    const o = document.createElement("option"); o.value = k; o.textContent = k;
    if (k === activeMelody) o.selected = true;
    melodySel.appendChild(o);
  }});
  Object.keys(CFG.kits).forEach(k => {{
    const o = document.createElement("option"); o.value = k; o.textContent = k;
    if (k === activeKit) o.selected = true;
    kitSel.appendChild(o);
  }});
  Object.keys(CFG.keys).forEach(k => {{
    const o = document.createElement("option"); o.value = k; o.textContent = k;
    if (k === activeKey) o.selected = true;
    keySel.appendChild(o);
  }});
}}

function renderTeleprompter() {{
  teleScreen.innerHTML = "";
  const rawLines = String(CFG.teleprompterText || "").split(/\\r?\\n/).filter(l => l.trim().length > 0);
  teleLines = rawLines.length ? rawLines : ["Ready to spit — load lyrics from Bars & Song Builder."];
  teleLines.forEach((line, idx) => {{
    const div = document.createElement("div");
    div.className = "tele-line" + (idx === 0 ? " now" : "");
    div.dataset.idx = String(idx);
    div.textContent = line;
    teleScreen.appendChild(div);
  }});
  teleScreen.style.fontSize = teleFontSize + "px";
}}

function highlightTeleLine(idx) {{
  if (!teleLines.length) return;
  const target = idx % teleLines.length;
  const nodes = teleScreen.querySelectorAll(".tele-line");
  nodes.forEach((n, i) => n.classList.toggle("now", i === target));
  if (chkTeleSync.checked && nodes[target]) {{
    nodes[target].scrollIntoView({{ block: "center", behavior: "smooth" }});
  }}
}}

function loadDrumDNA(name, updateTempo) {{
  const d = CFG.drums[name];
  if (!d) return;
  activeDrum = name;
  state.kick = d.kick.slice();
  state.snare = d.snare.slice();
  state.hat = d.hat.slice();
  if (updateTempo) {{
    bpm = d.bpm;
    bpmSlider.value = String(bpm);
    bpmVal.textContent = String(bpm);
    if (d.kit && CFG.kits[d.kit]) {{
      activeKit = d.kit;
      kitSel.value = activeKit;
      if (roomWetGain && audioCtx) roomWetGain.gain.setTargetAtTime(currentKit().room_wet, audioCtx.currentTime, 0.04);
    }}
  }}
  grit = d.grit != null ? d.grit : 48;
  gritSlider.value = String(grit);
  gritVal.textContent = grit + "%";
  swing = d.swing;
  swingSlider.value = String(swing);
  swingVal.textContent = swing + "%";
  tripletHats = Boolean(d.triplet_hats);
  chkTriplet.checked = tripletHats;
  buildGrid();
}}

function loadMelodyDNA(name) {{
  const m = CFG.melodies[name];
  if (!m) return;
  activeMelody = name;
  state.bass = m.bass.slice();
  state.chord = m.chord.slice();
  state.bass_notes = m.bass_notes.slice();
  state.chord_roots = m.chord_roots.slice();
  state.voice = m.voice;
  buildGrid();
}}

function buildGrid() {{
  if (!gridEl) return;
  gridEl.innerHTML = "";
  TRACKS.forEach(tr => {{
    const row = document.createElement("div");
    row.className = "track-row";
    const lbl = document.createElement("div");
    lbl.className = "track-label";
    const nameSpan = document.createElement("span");
    nameSpan.textContent = tr.label;
    const muteBtn = document.createElement("button");
    muteBtn.type = "button";
    muteBtn.className = "mute-btn" + (state.muted[tr.id] ? " muted" : "");
    muteBtn.textContent = state.muted[tr.id] ? "OFF" : "ON";
    muteBtn.addEventListener("click", () => {{
      state.muted[tr.id] = !state.muted[tr.id];
      muteBtn.classList.toggle("muted", state.muted[tr.id]);
      muteBtn.textContent = state.muted[tr.id] ? "OFF" : "ON";
    }});
    lbl.appendChild(nameSpan); lbl.appendChild(muteBtn);
    row.appendChild(lbl);

    for (let s = 0; s < 16; s++) {{
      const pad = document.createElement("button");
      pad.type = "button";
      pad.className = "pad " + tr.cls + (s % 4 === 0 ? " beat-start" : "") + (state[tr.id][s] ? " active" : "");
      pad.dataset.track = tr.id;
      pad.dataset.step = String(s);
      pad.addEventListener("click", () => {{
        state[tr.id][s] = state[tr.id][s] ? 0 : 1;
        pad.classList.toggle("active", Boolean(state[tr.id][s]));
      }});
      row.appendChild(pad);
    }}
    gridEl.appendChild(row);
  }});
}}

function makeNoiseBuf(ac) {{
  const len = Math.floor(ac.sampleRate * 0.6);
  const b = ac.createBuffer(1, len, ac.sampleRate);
  const data = b.getChannelData(0);
  for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
  return b;
}}

function makeRoomImpulse(ac, sec, decay) {{
  const len = Math.floor(ac.sampleRate * sec);
  const buf = ac.createBuffer(2, len, ac.sampleRate);
  for (let ch = 0; ch < 2; ch++) {{
    const d = buf.getChannelData(ch);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, decay);
  }}
  return buf;
}}

function makeGritCurve(amount) {{
  const k = 1 + (amount / 100) * 18;
  const n = 256;
  const curve = new Float32Array(n);
  for (let i = 0; i < n; i++) {{
    const x = (i * 2) / n - 1;
    curve[i] = ((1 + k) * x) / (1 + k * Math.abs(x));
  }}
  return curve;
}}

function ensureAudio() {{
  if (!audioCtx) {{
    const AC = window.AudioContext || window.webkitAudioContext;
    audioCtx = new AC();
    masterGain = audioCtx.createGain();
    masterGain.gain.value = masterVol;

    const conv = audioCtx.createConvolver();
    conv.buffer = makeRoomImpulse(audioCtx, 0.95, 2.8);
    roomBus = audioCtx.createGain();
    roomWetGain = audioCtx.createGain();
    roomWetGain.gain.value = currentKit().room_wet;
    roomBus.connect(conv); conv.connect(roomWetGain); roomWetGain.connect(masterGain);

    masterFilter = audioCtx.createBiquadFilter();
    masterFilter.type = "lowpass";
    masterFilter.frequency.value = underwaterActive ? 540 : 18500;
    masterFilter.Q.value = underwaterActive ? 2.2 : 0.7;

    const comp = audioCtx.createDynamicsCompressor();
    comp.threshold.value = -9;
    comp.knee.value = 10;
    comp.ratio.value = 6;
    comp.attack.value = 0.002;
    comp.release.value = 0.13;

    analyser = audioCtx.createAnalyser();
    analyser.fftSize = 128;

    masterGain.connect(masterFilter);
    masterFilter.connect(comp);
    comp.connect(analyser);
    analyser.connect(audioCtx.destination);
    noiseBuffer = makeNoiseBuf(audioCtx);
  }}
  if (audioCtx.state === "suspended") audioCtx.resume();
  try {{
    const silent = audioCtx.createBuffer(1, 1, audioCtx.sampleRate);
    const s = audioCtx.createBufferSource();
    s.buffer = silent;
    s.connect(audioCtx.destination);
    s.start(0);
  }} catch (e) {{}}
}}

function midiToFreq(m) {{ return 440 * Math.pow(2, (m - 69) / 12); }}

function trigMetronome(ac, dest, time, accent) {{
  const osc = ac.createOscillator(), g = ac.createGain();
  osc.type = "triangle"; osc.frequency.setValueAtTime(accent ? 1320 : 880, time);
  g.gain.setValueAtTime(0.28, time); g.gain.exponentialRampToValueAtTime(0.001, time + 0.07);
  osc.connect(g); g.connect(dest); osc.start(time); osc.stop(time + 0.08);
}}

// Layered Studio Kick (sub boom + mid punch + beater click transient)
function trigKick(ac, dest, nBuf, time, kit) {{
  const sub = ac.createOscillator(), sg = ac.createGain();
  sub.type = "sine";
  sub.frequency.setValueAtTime(165, time);
  sub.frequency.exponentialRampToValueAtTime(42, time + 0.075);
  sg.gain.setValueAtTime(1.05, time);
  sg.gain.exponentialRampToValueAtTime(0.001, time + kit.kick_decay);
  sub.connect(sg); sg.connect(dest);
  sub.start(time); sub.stop(time + kit.kick_decay + 0.02);

  // Crisp transient click layer so kick cuts cleanly through iPhone speakers
  const click = ac.createBufferSource(), cf = ac.createBiquadFilter(), cg = ac.createGain();
  click.buffer = nBuf;
  cf.type = "bandpass"; cf.frequency.value = 2900; cf.Q.value = 1.4;
  cg.gain.setValueAtTime(kit.kick_click, time);
  cg.gain.exponentialRampToValueAtTime(0.001, time + 0.018);
  click.connect(cf); cf.connect(cg); cg.connect(dest);
  click.start(time); click.stop(time + 0.022);
}}

// Layered Studio Snare + Triple-Flam Clap
function trigSnare(ac, dest, rBus, nBuf, time, kit) {{
  // Snare shell body
  const body = ac.createOscillator(), bg = ac.createGain();
  body.type = "triangle";
  body.frequency.setValueAtTime(225, time);
  body.frequency.exponentialRampToValueAtTime(120, time + 0.07);
  bg.gain.setValueAtTime(0.45, time);
  bg.gain.exponentialRampToValueAtTime(0.001, time + 0.11);
  body.connect(bg); bg.connect(dest);
  body.start(time); body.stop(time + 0.12);

  // Snare wire snap
  const wire = ac.createBufferSource(), wf = ac.createBiquadFilter(), wg = ac.createGain();
  wire.buffer = nBuf; wf.type = "highpass"; wf.frequency.value = 1800;
  wg.gain.setValueAtTime(0.50, time); wg.gain.exponentialRampToValueAtTime(0.001, time + 0.16);
  wire.connect(wf); wf.connect(wg); wg.connect(dest);
  if (rBus) wg.connect(rBus);
  wire.start(time); wire.stop(time + 0.17);

  // Layered 3-flam studio clap
  if (kit.clap_layer > 0.1) {{
    [0, 0.011, 0.022].forEach((off, idx) => {{
      const cl = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
      cl.buffer = nBuf; f.type = "bandpass"; f.frequency.value = 1350; f.Q.value = 1.2;
      g.gain.setValueAtTime(kit.clap_layer * (idx === 2 ? 0.65 : 0.45), time + off);
      g.gain.exponentialRampToValueAtTime(0.001, time + off + (idx === 2 ? 0.14 : 0.025));
      cl.connect(f); f.connect(g); g.connect(dest);
      if (rBus && idx === 2) g.connect(rBus);
      cl.start(time + off); cl.stop(time + off + 0.15);
    }});
  }}
}}

// True TR-808 Metallic Inharmonic Hi-Hat Cluster + Air Noise
function trigHat(ac, dest, nBuf, time, gainScale, kit) {{
  const ratios = [205.3, 304.4, 369.6, 522.7, 540.0, 800.0];
  const hp = ac.createBiquadFilter(); hp.type = "highpass"; hp.frequency.value = kit.hat_bright;
  const g = ac.createGain();
  g.gain.setValueAtTime(0.16 * (gainScale || 1), time);
  g.gain.exponentialRampToValueAtTime(0.001, time + 0.048);
  hp.connect(g); g.connect(dest);

  ratios.forEach(freq => {{
    const o = ac.createOscillator();
    o.type = "square"; o.frequency.value = freq;
    o.connect(hp); o.start(time); o.stop(time + 0.052);
  }});

  const air = ac.createBufferSource(), ag = ac.createGain();
  air.buffer = nBuf;
  ag.gain.setValueAtTime(0.14 * (gainScale || 1), time);
  ag.gain.exponentialRampToValueAtTime(0.001, time + 0.042);
  air.connect(hp); air.start(time); air.stop(time + 0.045);
}}

function trigBass808(ac, dest, time, step, stepDur) {{
  const root = (CFG.keys[activeKey] || 48) - 12;
  const semi = state.bass_notes[step] || 0;
  const freq = midiToFreq(root + semi);
  const osc = ac.createOscillator(), sub = ac.createOscillator();
  const shaper = ac.createWaveShaper(); shaper.curve = makeGritCurve(grit);
  const filt = ac.createBiquadFilter(), g = ac.createGain();

  osc.type = "triangle"; sub.type = "sine";
  filt.type = "lowpass"; filt.frequency.value = grit > 40 ? 720 : 350;

  if (state.voice === "glide" && semi > 0) {{
    osc.frequency.setValueAtTime(midiToFreq(root), time);
    osc.frequency.exponentialRampToValueAtTime(freq, time + Math.min(0.11, stepDur * 0.8));
    sub.frequency.setValueAtTime(midiToFreq(root), time);
    sub.frequency.exponentialRampToValueAtTime(freq, time + Math.min(0.11, stepDur * 0.8));
  }} else {{
    osc.frequency.setValueAtTime(freq, time); sub.frequency.setValueAtTime(freq, time);
  }}

  const dur = Math.max(0.28, stepDur * 2.4);
  g.gain.setValueAtTime(0.001, time);
  g.gain.linearRampToValueAtTime(0.68, time + 0.014);
  g.gain.exponentialRampToValueAtTime(0.001, time + dur);

  osc.connect(shaper); sub.connect(shaper); shaper.connect(filt); filt.connect(g); g.connect(dest);
  osc.start(time); sub.start(time);
  osc.stop(time + dur + 0.03); sub.stop(time + dur + 0.03);
}}

// Multi-harmonic Acoustic Piano / Lush Detuned Strings / G-Funk Lead
function trigChord(ac, dest, rBus, time, step, stepDur) {{
  const voice = state.voice;
  if (voice === "banjo") {{
    // Plucked country banjo / outlaw guitar twang
    const noteMidi = (CFG.keys[activeKey] || 48) + 12 + (state.chord_roots[step] || 0);
    const f0 = midiToFreq(noteMidi);
    const o1 = ac.createOscillator(), o2 = ac.createOscillator();
    o1.type = "sawtooth"; o2.type = "triangle";
    o1.frequency.setValueAtTime(f0 * 1.015, time);
    o1.frequency.exponentialRampToValueAtTime(f0, time + 0.025);
    o2.frequency.setValueAtTime(f0 * 2.0, time);
    const bp = ac.createBiquadFilter();
    bp.type = "bandpass";
    bp.frequency.setValueAtTime(2200, time);
    bp.frequency.exponentialRampToValueAtTime(950, time + 0.22);
    bp.Q.value = 1.6;
    const bg = ac.createGain();
    bg.gain.setValueAtTime(0.001, time);
    bg.gain.linearRampToValueAtTime(0.32, time + 0.004);
    bg.gain.exponentialRampToValueAtTime(0.001, time + 0.26);
    o1.connect(bp); o2.connect(bp); bp.connect(bg); bg.connect(dest);
    if (rBus) bg.connect(rBus);
    o1.start(time); o2.start(time);
    o1.stop(time + 0.28); o2.stop(time + 0.28);
    return;
  }}
  if (voice === "gfunk") {{
    const leadMidi = (CFG.keys[activeKey] || 48) + 24 + (state.chord_roots[step] || 0);
    const osc = ac.createOscillator(), g = ac.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(midiToFreq(leadMidi - 2), time);
    osc.frequency.exponentialRampToValueAtTime(midiToFreq(leadMidi), time + 0.08);
    const dur = Math.max(0.32, stepDur * 2.8);
    g.gain.setValueAtTime(0.001, time); g.gain.linearRampToValueAtTime(0.22, time + 0.03);
    g.gain.exponentialRampToValueAtTime(0.001, time + dur);
    osc.connect(g); g.connect(dest); if (rBus) g.connect(rBus);
    osc.start(time); osc.stop(time + dur + 0.03);
    return;
  }}

  const root = (CFG.keys[activeKey] || 48) + 12 + (state.chord_roots[step] || 0);
  const intervals = voice === "strings" ? [-12, 0, 3, 7, 12] : [0, 3, 7];
  const dur = voice === "strings" || voice === "pad" ? Math.max(0.80, stepDur * 6) : Math.max(0.32, stepDur * 2.6);

  const filt = ac.createBiquadFilter(); filt.type = "lowpass";
  filt.frequency.setValueAtTime(voice === "strings" ? 2100 : (voice === "piano" ? 3200 : 1500), time);
  if (voice === "piano") filt.frequency.exponentialRampToValueAtTime(620, time + dur);

  const g = ac.createGain();
  const attack = voice === "strings" ? 0.14 : (voice === "pad" ? 0.22 : 0.006);
  const peak = voice === "strings" ? 0.14 : (voice === "piano" ? 0.24 : 0.16);
  g.gain.setValueAtTime(0.001, time);
  g.gain.linearRampToValueAtTime(peak, time + attack);
  g.gain.exponentialRampToValueAtTime(0.001, time + dur);

  filt.connect(g); g.connect(dest); if (rBus) g.connect(rBus);

  intervals.forEach((iv, idx) => {{
    const f0 = midiToFreq(root + iv);
    const osc = ac.createOscillator();
    osc.type = voice === "piano" ? "triangle" : "sawtooth";
    osc.frequency.setValueAtTime(f0, time);
    if (voice === "strings" || voice === "pad") osc.detune.value = (idx - 2) * 6;
    osc.connect(filt); osc.start(time); osc.stop(time + dur + 0.04);

    if (voice === "piano") {{
      // Second harmonic overtone for realistic studio piano bell sheen
      const h2 = ac.createOscillator(), hg = ac.createGain();
      h2.type = "sine"; h2.frequency.setValueAtTime(f0 * 2, time);
      hg.gain.setValueAtTime(0.32, time); hg.gain.exponentialRampToValueAtTime(0.001, time + dur * 0.45);
      h2.connect(hg); hg.connect(filt); h2.start(time); h2.stop(time + dur * 0.5);
    }}
  }});
}}

function scheduleStep(step, time, stepDur) {{
  if (countInRemaining > 0) {{
    if (step % 4 === 0) {{
      trigMetronome(audioCtx, masterGain, time, countInRemaining === 4);
      const beatNum = 5 - countInRemaining;
      const delayMs = Math.max(0, (time - audioCtx.currentTime) * 1000);
      setTimeout(() => {{
        stepReadout.textContent = "COUNT " + beatNum;
        dnaReadout.textContent = "Get Ready...";
        bdots.forEach((d, idx) => d.classList.toggle("lit", idx === (beatNum - 1)));
      }}, delayMs);
      countInRemaining--;
    }}
    return;
  }}

  const kit = currentKit();
  const snareBuildSteps = [0, 4, 8, 10, 12, 13, 14, 15];
  if (!dropDrumsActive) {{
    if (state.kick[step] && !state.muted.kick) trigKick(audioCtx, masterGain, noiseBuffer, time, kit);
    if (state.snare[step] && !state.muted.snare) trigSnare(audioCtx, masterGain, roomBus, noiseBuffer, time, kit);
    if (state.hat[step] && !state.muted.hat) {{
      trigHat(audioCtx, masterGain, noiseBuffer, time, 1.0, kit);
      if (tripletHats && (step === 6 || step === 14)) {{
        trigHat(audioCtx, masterGain, noiseBuffer, time + stepDur / 3, 0.72, kit);
        trigHat(audioCtx, masterGain, noiseBuffer, time + (2 * stepDur) / 3, 0.86, kit);
      }}
    }}
    if (state.bass[step] && !state.muted.bass) trigBass808(audioCtx, masterGain, time, step, stepDur);
    if (state.chord[step] && !state.muted.chord) trigChord(audioCtx, masterGain, roomBus, time, step, stepDur);
  }} else if (breakdownMode === "strip") {{
    if (state.bass[step] && !state.muted.bass) trigBass808(audioCtx, masterGain, time, step, stepDur);
    if (state.chord[step] && !state.muted.chord) trigChord(audioCtx, masterGain, roomBus, time, step, stepDur);
  }} else if (breakdownMode === "halftime") {{
    if ((step === 0 || step === 10) && !state.muted.kick) trigKick(audioCtx, masterGain, noiseBuffer, time, kit);
    if (step === 8 && !state.muted.snare) trigSnare(audioCtx, masterGain, roomBus, noiseBuffer, time, kit);
    if (step % 4 === 0 && !state.muted.hat) trigHat(audioCtx, masterGain, noiseBuffer, time, 0.75, kit);
    if (state.bass[step] && !state.muted.bass) trigBass808(audioCtx, masterGain, time, step, stepDur);
    if (state.chord[step] && !state.muted.chord) trigChord(audioCtx, masterGain, roomBus, time, step, stepDur);
  }} else if (breakdownMode === "snare_build") {{
    if (snareBuildSteps.indexOf(step) !== -1 && !state.muted.snare) trigSnare(audioCtx, masterGain, roomBus, noiseBuffer, time, kit);
    if (state.chord[step] && !state.muted.chord) trigChord(audioCtx, masterGain, roomBus, time, step, stepDur);
  }}
  // breakdownMode === "acapella": all 5 tracks muted while beat-dots + teleprompter keep exact tempo

  const curBar = barCount + 1;
  const curBeat = Math.floor(step / 4) + 1;
  const delayMs = Math.max(0, (time - audioCtx.currentTime) * 1000);
  setTimeout(() => {{
    if (!isPlaying) return;
    if (dropDrumsActive) {{
      stepReadout.textContent = breakdownMode === "halftime" ? "HALF-TIME" : (breakdownMode === "snare_build" ? "SNARE BUILD" : (breakdownMode === "acapella" ? "ACAPELLA" : "BREAKDOWN"));
    }} else {{
      stepReadout.textContent = "STEP " + (step + 1);
    }}
    dnaReadout.textContent = "Bar " + curBar + " · Beat " + curBeat;
    bdots.forEach((d, idx) => d.classList.toggle("lit", idx === (curBeat - 1)));
    if (gridEl) {{
      gridEl.querySelectorAll(".pad.current").forEach(p => p.classList.remove("current"));
      gridEl.querySelectorAll('.pad[data-step="' + step + '"]').forEach(p => p.classList.add("current"));
    }}
    if (step === 0 && (curBar - 1) % 2 === 0) highlightTeleLine(Math.floor((curBar - 1) / 2));
  }}, delayMs);
}}

function scheduler() {{
  const stepDur = 60.0 / bpm / 4.0;
  while (nextNoteTime < audioCtx.currentTime + 0.12) {{
    const swingOffset = (currentStep % 2 === 1) ? stepDur * (swing / 100) * 0.5 : 0;
    scheduleStep(currentStep, nextNoteTime + swingOffset, stepDur);
    nextNoteTime += stepDur;
    currentStep = (currentStep + 1) % 16;
    if (currentStep === 0 && countInRemaining === 0) barCount++;
  }}
}}

function startPlayback(withCountIn) {{
  ensureAudio();
  if (isPlaying) stopPlayback();
  isPlaying = true;
  currentStep = 0; barCount = 0;
  countInRemaining = withCountIn ? 4 : 0;
  nextNoteTime = audioCtx.currentTime + 0.05;
  btnPlay.textContent = "Stop Beat";
  btnPlay.classList.add("playing");
  timerId = setInterval(scheduler, 25);
}}

function stopPlayback() {{
  isPlaying = false;
  if (timerId) clearInterval(timerId);
  timerId = null;
  btnPlay.textContent = "Play Beat";
  btnPlay.classList.remove("playing");
  stepReadout.textContent = "READY";
  dnaReadout.textContent = "Bar 1 · Beat 1";
  bdots.forEach(d => d.classList.remove("lit"));
  if (gridEl) gridEl.querySelectorAll(".pad.current").forEach(p => p.classList.remove("current"));
}}

function encodeWavStereo(audioBuffer) {{
  const numCh = audioBuffer.numberOfChannels, len = audioBuffer.length, sr = audioBuffer.sampleRate;
  const dataBytes = len * numCh * 2;
  const buf = new ArrayBuffer(44 + dataBytes), view = new DataView(buf);
  const writeStr = (off, str) => {{ for (let i = 0; i < str.length; i++) view.setUint8(off + i, str.charCodeAt(i)); }};
  writeStr(0, "RIFF"); view.setUint32(4, 36 + dataBytes, true); writeStr(8, "WAVE");
  writeStr(12, "fmt "); view.setUint32(16, 16, true); view.setUint16(20, 1, true);
  view.setUint16(22, numCh, true); view.setUint32(24, sr, true); view.setUint32(28, sr * numCh * 2, true);
  view.setUint16(32, numCh * 2, true); view.setUint16(34, 16, true);
  writeStr(36, "data"); view.setUint32(40, dataBytes, true);
  const chData = [];
  for (let c = 0; c < numCh; c++) chData.push(audioBuffer.getChannelData(c));
  let offset = 44;
  for (let i = 0; i < len; i++) {{
    for (let c = 0; c < numCh; c++) {{
      const s = Math.max(-1, Math.min(1, chData[c][i]));
      view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true);
      offset += 2;
    }}
  }}
  return new Blob([buf], {{ type: "audio/wav" }});
}}

async function bounceBeatLoopWav() {{
  if (!CFG.isPro) return;
  ensureAudio();
  const btn = document.getElementById("btnBounceBeat");
  if (!btn) return;
  const oldTxt = btn.textContent;
  btn.textContent = "Rendering 8 bars...";
  btn.disabled = true;
  try {{
    const sr = 44100, stepDur = 60.0 / bpm / 4.0, totalSteps = 16 * 8;
    const totalSec = totalSteps * stepDur + 0.9;
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const off = new OAC(2, Math.ceil(totalSec * sr), sr);
    const out = off.createGain(); out.gain.value = 0.88;
    const conv = off.createConvolver(); conv.buffer = makeRoomImpulse(off, 0.95, 2.8);
    const rBus = off.createGain(), rWet = off.createGain();
    const kit = currentKit(); rWet.gain.value = kit.room_wet;
    rBus.connect(conv); conv.connect(rWet); rWet.connect(out);
    const comp = off.createDynamicsCompressor(); comp.threshold.value = -9; comp.ratio.value = 5;
    out.connect(comp); comp.connect(off.destination);
    const nBuf = makeNoiseBuf(off);

    for (let i = 0; i < totalSteps; i++) {{
      const step = i % 16;
      const sw = (step % 2 === 1) ? stepDur * (swing / 100) * 0.5 : 0;
      const t = 0.02 + i * stepDur + sw;
      if (state.kick[step] && !state.muted.kick) trigKick(off, out, nBuf, t, kit);
      if (state.snare[step] && !state.muted.snare) trigSnare(off, out, rBus, nBuf, t, kit);
      if (state.hat[step] && !state.muted.hat) {{
        trigHat(off, out, nBuf, t, 1.0, kit);
        if (tripletHats && (step === 6 || step === 14)) {{
          trigHat(off, out, nBuf, t + stepDur / 3, 0.72, kit);
          trigHat(off, out, nBuf, t + (2 * stepDur) / 3, 0.86, kit);
        }}
      }}
      if (state.bass[step] && !state.muted.bass) trigBass808(off, out, t, step, stepDur);
      if (state.chord[step] && !state.muted.chord) trigChord(off, out, rBus, t, step, stepDur);
    }}

    const rendered = await off.startRendering();
    const blob = encodeWavStereo(rendered);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = "jets_sound_rocket_beat_" + bpm + "bpm.wav";
    document.body.appendChild(a); a.click();
    setTimeout(() => {{ URL.revokeObjectURL(url); a.remove(); }}, 1500);
  }} finally {{
    btn.textContent = oldTxt; btn.disabled = false;
  }}
}}

function drawVisualizer() {{
  requestAnimationFrame(drawVisualizer);
  const w = canvas.width, h = canvas.height;
  ctx2d.fillStyle = "#07090e"; ctx2d.fillRect(0, 0, w, h);
  if (!analyser || !isPlaying) {{
    ctx2d.strokeStyle = "#1f2937"; ctx2d.lineWidth = 2;
    ctx2d.beginPath(); ctx2d.moveTo(0, h / 2); ctx2d.lineTo(w, h / 2); ctx2d.stroke();
    return;
  }}
  const bins = analyser.frequencyBinCount, freq = new Uint8Array(bins);
  analyser.getByteFrequencyData(freq);
  const barW = (w / bins) * 0.85, gap = (w / bins) * 0.15;
  for (let i = 0; i < bins; i++) {{
    const v = freq[i] / 255, bh = Math.max(3, v * (h - 10));
    const grad = ctx2d.createLinearGradient(0, h, 0, h - bh);
    grad.addColorStop(0, underwaterActive ? "#06b6d4" : "#7c3aed");
    grad.addColorStop(0.65, dropDrumsActive ? "#10b981" : "#f97316");
    grad.addColorStop(1, "#fde047");
    ctx2d.fillStyle = grad;
    ctx2d.fillRect(i * (barW + gap), h - bh, barW, bh);
  }}
}}

// Wiring
drumSel.addEventListener("change", e => loadDrumDNA(e.target.value, true));
melodySel.addEventListener("change", e => loadMelodyDNA(e.target.value));
kitSel.addEventListener("change", e => {{
  activeKit = e.target.value;
  if (roomWetGain && audioCtx) roomWetGain.gain.setTargetAtTime(currentKit().room_wet, audioCtx.currentTime, 0.04);
}});
keySel.addEventListener("change", e => {{ activeKey = e.target.value; }});
bpmSlider.addEventListener("input", e => {{ bpm = Number(e.target.value); bpmVal.textContent = String(bpm); }});
gritSlider.addEventListener("input", e => {{ grit = Number(e.target.value); gritVal.textContent = grit + "%"; }});
swingSlider.addEventListener("input", e => {{ swing = Number(e.target.value); swingVal.textContent = swing + "%"; }});
volSlider.addEventListener("input", e => {{
  masterVol = Number(e.target.value) / 100; volVal.textContent = e.target.value + "%";
  if (masterGain) masterGain.gain.value = masterVol;
}});
chkTriplet.addEventListener("change", e => {{ tripletHats = e.target.checked; }});
btnPlay.addEventListener("click", () => isPlaying ? stopPlayback() : startPlayback(false));
btnCountIn.addEventListener("click", () => startPlayback(true));

function syncMasterFilter() {{
  if (!masterFilter || !audioCtx) return;
  const freq = underwaterActive ? 540 : ((dropDrumsActive && breakdownMode === "halftime") ? 850 : 18500);
  const qVal = underwaterActive ? 2.2 : ((dropDrumsActive && breakdownMode === "halftime") ? 1.5 : 0.7);
  masterFilter.frequency.setTargetAtTime(freq, audioCtx.currentTime, 0.06);
  masterFilter.Q.setTargetAtTime(qVal, audioCtx.currentTime, 0.06);
}}

const breakdownSel = document.getElementById("breakdownSelect");
if (breakdownSel) breakdownSel.addEventListener("change", e => {{
  breakdownMode = e.target.value || "strip";
  syncMasterFilter();
}});
const btnDrop = document.getElementById("btnDropDrums");
if (btnDrop) btnDrop.addEventListener("click", () => {{
  dropDrumsActive = !dropDrumsActive;
  btnDrop.classList.toggle("active", dropDrumsActive);
  btnDrop.textContent = dropDrumsActive ? "BREAKDOWN LIVE (Tap to Drop Back In)" : "TRIGGER BREAKDOWN";
  syncMasterFilter();
}});
const btnUnder = document.getElementById("btnUnderwater");
if (btnUnder) btnUnder.addEventListener("click", () => {{
  underwaterActive = !underwaterActive;
  btnUnder.classList.toggle("active", underwaterActive);
  syncMasterFilter();
}});
const btnReload = document.getElementById("btnReload");
if (btnReload) btnReload.addEventListener("click", () => {{
  dropDrumsActive = false;
  if (btnDrop) {{ btnDrop.classList.remove("active"); btnDrop.textContent = "TRIGGER BREAKDOWN"; }}
  syncMasterFilter();
  startPlayback(false); highlightTeleLine(0);
}});
const btnBounceBeat = document.getElementById("btnBounceBeat");
if (btnBounceBeat) btnBounceBeat.addEventListener("click", bounceBeatLoopWav);

function playDjCowbell() {{
  ensureAudio();
  const t = audioCtx.currentTime + 0.01;
  const bp = audioCtx.createBiquadFilter();
  bp.type = "bandpass"; bp.frequency.value = 1150; bp.Q.value = 2.6;
  const g = audioCtx.createGain();
  g.gain.setValueAtTime(0.6, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.22);
  bp.connect(g); g.connect(masterGain);
  [540, 800].forEach(freq => {{
    const o = audioCtx.createOscillator();
    o.type = "square"; o.frequency.setValueAtTime(freq, t);
    o.connect(bp); o.start(t); o.stop(t + 0.23);
  }});
}}

function playDjHorn() {{
  ensureAudio();
  const t = audioCtx.currentTime + 0.01;
  [0, 0.14, 0.28].forEach((off, idx) => {{
    const dur = idx === 2 ? 0.42 : 0.11;
    [392, 494, 587].forEach(f => {{
      const o = audioCtx.createOscillator(), g = audioCtx.createGain();
      o.type = "sawtooth";
      o.frequency.setValueAtTime(f * 0.95, t + off);
      o.frequency.linearRampToValueAtTime(f, t + off + 0.03);
      g.gain.setValueAtTime(0.14, t + off);
      g.gain.exponentialRampToValueAtTime(0.001, t + off + dur);
      o.connect(g); g.connect(masterGain);
      if (roomBus) g.connect(roomBus);
      o.start(t + off); o.stop(t + off + dur + 0.02);
    }});
  }});
}}

function playDjSiren() {{
  ensureAudio();
  const t = audioCtx.currentTime + 0.01;
  // Classic UK/Aussie Drill & Dub Siren (rising + falling LFO sweep through echo!)
  const o = audioCtx.createOscillator(), lfo = audioCtx.createOscillator(), lfoG = audioCtx.createGain(), g = audioCtx.createGain();
  o.type = "sawtooth";
  o.frequency.setValueAtTime(680, t);
  o.frequency.exponentialRampToValueAtTime(1180, t + 0.35);
  o.frequency.exponentialRampToValueAtTime(620, t + 0.72);
  o.frequency.exponentialRampToValueAtTime(1240, t + 1.05);
  lfo.type = "sine"; lfo.frequency.value = 8.5; lfoG.gain.value = 110;
  lfo.connect(lfoG); lfoG.connect(o.frequency);
  const lp = audioCtx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 2400;
  g.gain.setValueAtTime(0.001, t);
  g.gain.linearRampToValueAtTime(0.28, t + 0.04);
  g.gain.setValueAtTime(0.24, t + 0.85);
  g.gain.exponentialRampToValueAtTime(0.001, t + 1.25);
  o.connect(lp); lp.connect(g); g.connect(masterGain);
  if (roomBus) g.connect(roomBus);
  o.start(t); lfo.start(t); o.stop(t + 1.28); lfo.stop(t + 1.28);
}}

function playDjScratch() {{
  ensureAudio();
  const t = audioCtx.currentTime + 0.01;
  // Crisp turntable wiki-wiki vinyl scratch drop
  [0, 0.11].forEach((off, idx) => {{
    const src = audioCtx.createBufferSource();
    src.buffer = noiseBuffer || makeNoiseBuf(audioCtx);
    const bp = audioCtx.createBiquadFilter();
    bp.type = "bandpass"; bp.Q.value = 4.2;
    bp.frequency.setValueAtTime(idx === 0 ? 500 : 1900, t + off);
    bp.frequency.exponentialRampToValueAtTime(idx === 0 ? 2200 : 420, t + off + 0.09);
    const g = audioCtx.createGain();
    g.gain.setValueAtTime(0.5, t + off);
    g.gain.exponentialRampToValueAtTime(0.001, t + off + 0.1);
    src.connect(bp); bp.connect(g); g.connect(masterGain);
    src.start(t + off); src.stop(t + off + 0.11);
  }});
}}

const btnDjCowbell = document.getElementById("btnDjCowbell");
if (btnDjCowbell) btnDjCowbell.addEventListener("click", playDjCowbell);
const btnDjHorn = document.getElementById("btnDjHorn");
if (btnDjHorn) btnDjHorn.addEventListener("click", playDjHorn);
const btnDjSiren = document.getElementById("btnDjSiren");
if (btnDjSiren) btnDjSiren.addEventListener("click", playDjSiren);
const btnDjScratch = document.getElementById("btnDjScratch");
if (btnDjScratch) btnDjScratch.addEventListener("click", playDjScratch);
const btnFill = document.getElementById("btnFill");
if (btnFill) btnFill.addEventListener("click", () => {{
  for (let s = 12; s < 16; s++) {{
    state.hat[s] = Math.random() > 0.25 ? 1 : 0;
    state.kick[s] = (s === 14 && Math.random() > 0.4) ? 1 : state.kick[s];
  }}
  buildGrid();
}});
const btnReset = document.getElementById("btnReset");
if (btnReset) btnReset.addEventListener("click", () => {{ loadDrumDNA(activeDrum, false); loadMelodyDNA(activeMelody); }});
const btnClear = document.getElementById("btnClear");
if (btnClear) btnClear.addEventListener("click", () => {{
  ["kick", "snare", "hat", "bass", "chord"].forEach(t => {{ state[t] = new Array(16).fill(0); }});
  buildGrid();
}});
document.getElementById("btnTeleReset").addEventListener("click", () => {{ teleScreen.scrollTop = 0; highlightTeleLine(0); }});
document.getElementById("btnFontUp").addEventListener("click", () => {{ teleFontSize = Math.min(26, teleFontSize + 2); teleScreen.style.fontSize = teleFontSize + "px"; }});
document.getElementById("btnFontDown").addEventListener("click", () => {{ teleFontSize = Math.max(12, teleFontSize - 2); teleScreen.style.fontSize = teleFontSize + "px"; }});

// Boot
initSelects();
loadDrumDNA(activeDrum, false);
bpm = CFG.defaultBpm; bpmSlider.value = String(bpm); bpmVal.textContent = String(bpm);
loadMelodyDNA(activeMelody);
renderTeleprompter();
drawVisualizer();
</script>
</body>
</html>"""
