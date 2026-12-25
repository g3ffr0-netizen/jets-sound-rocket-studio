"""Genre-DNA Web Audio Beat Mixer, 16-step sequencer, visualizer, and BPM teleprompter."""

from __future__ import annotations

import json
from typing import Any

# Each 16-step pattern uses 0 (off) or 1 (on) for percussion, and scale degrees
# (None = rest, integer = semitone offset from root) for 808 and chords.
DRUM_PRESETS: dict[str, dict[str, Any]] = {
    "Aussie / UK Drill": {
        "bpm": 142,
        "swing": 12,
        "triplet_hats": True,
        "description": "Sliding 142 BPM drill pocket with delayed snare hits and crisp hat skips.",
        "kick":  [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "hat":   [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0],
    },
    "Trap 808": {
        "bpm": 140,
        "swing": 5,
        "triplet_hats": True,
        "description": "Hard-hitting 140 BPM trap bounce with snare on 3 and rapid hi-hat rolls.",
        "kick":  [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1],
    },
    "90s Boom Bap": {
        "bpm": 90,
        "swing": 24,
        "triplet_hats": False,
        "description": "Head-nod 90 BPM classic hip-hop swing with punchy kick and crisp crack.",
        "kick":  [1, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1],
    },
    "Lo-Fi Chill": {
        "bpm": 78,
        "swing": 28,
        "triplet_hats": False,
        "description": "Laid-back 78 BPM late-night groove built for storytelling and smooth flows.",
        "kick":  [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1],
        "hat":   [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0],
    },
    "Dark Opera-Rap": {
        "bpm": 95,
        "swing": 8,
        "triplet_hats": False,
        "description": "Widescreen 95 BPM cinematic drums with heavy stage impact and dramatic space.",
        "kick":  [1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0],
        "snare": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        "hat":   [1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1],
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
    "Moody Piano": {
        "voice": "piano",
        "description": "Minor nocturnal piano stabs that leave clean pocket room for rapid bars.",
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


def _safe_json_for_script(payload: Any) -> str:
    """Serialize JSON safely for inline <script> embedding."""
    return json.dumps(payload).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def beat_studio_html(
    *,
    default_drum: str = "Aussie / UK Drill",
    default_melody: str = "Dark Operatic Strings",
    default_key: str = "C Minor",
    default_bpm: int | None = None,
    teleprompter_text: str = "",
    compact: bool = False,
) -> str:
    """Return a self-contained zero-CDN Web Audio Beat Mixer + Sequencer + Visualizer + Teleprompter."""
    drum_choice = default_drum if default_drum in DRUM_PRESETS else "Aussie / UK Drill"
    melody_choice = default_melody if default_melody in MELODY_PRESETS else "Dark Operatic Strings"
    key_choice = default_key if default_key in KEY_ROOT_MIDI else "C Minor"
    bpm_choice = int(default_bpm) if default_bpm is not None else int(DRUM_PRESETS[drum_choice]["bpm"])
    bpm_choice = max(65, min(165, bpm_choice))

    config = {
        "drums": DRUM_PRESETS,
        "melodies": MELODY_PRESETS,
        "keys": KEY_ROOT_MIDI,
        "defaultDrum": drum_choice,
        "defaultMelody": melody_choice,
        "defaultKey": key_choice,
        "defaultBpm": bpm_choice,
        "teleprompterText": teleprompter_text or (
            "Drop your bars in the Bars & Rhymes tab\n"
            "Hit 'Send to Booth Teleprompter'\n"
            "Press Play + Count-In and lock into the pocket\n"
            "One beat, one verse, zero distractions"
        ),
        "compact": bool(compact),
    }
    config_json = _safe_json_for_script(config)

    seq_section = "" if compact else """
      <div class="seq-wrap">
        <div class="seq-head">
          <span>16-Step Sequencer Grid (click pads to customize your beat)</span>
          <div class="seq-actions">
            <button id="btnFill" class="mini-btn" type="button">Randomize Fill</button>
            <button id="btnReset" class="mini-btn" type="button">Reset DNA</button>
            <button id="btnClear" class="mini-btn" type="button">Clear Pads</button>
          </div>
        </div>
        <div id="grid" class="grid"></div>
      </div>
    """

    html = f"""<!doctype html>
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
    gap: 12px;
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
    gap: 10px;
    align-items: flex-end;
    flex: 1;
  }}
  .field {{
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 145px;
    flex: 1;
  }}
  .field label {{
    font-size: 11px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--muted);
    font-weight: 600;
  }}
  select, input[type="range"] {{
    width: 100%;
  }}
  select {{
    background: var(--panel2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 13px;
    font-weight: 600;
  }}
  .transport {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }}
  .btn {{
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--text);
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.08s ease, background 0.15s ease;
  }}
  .btn:active {{ transform: scale(0.97); }}
  .btn-play {{
    background: linear-gradient(135deg, var(--accent), #6d28d9);
    border-color: #8b5cf6;
    min-width: 118px;
  }}
  .btn-play.playing {{
    background: linear-gradient(135deg, #dc2626, #b91c1c);
    border-color: #ef4444;
  }}
  .btn-count {{
    background: linear-gradient(135deg, #c2410c, #ea580c);
    border-color: #fb923c;
  }}
  .pill-toggle {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--panel2);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 7px 12px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    user-select: none;
  }}
  .pill-toggle input {{ accent-color: var(--accent2); }}
  .sliders-row {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 10px;
    background: rgba(11, 14, 20, 0.55);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 12px;
  }}
  .slider-box {{
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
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
    height: 76px;
    background: #07090e;
    border: 1px solid var(--border);
    border-radius: 10px;
    display: block;
  }}
  .status-badge {{
    background: var(--panel2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 14px;
    min-width: 120px;
    text-align: center;
  }}
  .status-badge .big {{
    font-size: 20px;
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
  .seq-wrap {{
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .seq-head {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: var(--muted);
  }}
  .seq-actions {{
    display: flex;
    gap: 6px;
  }}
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
  .mini-btn:hover {{ border-color: #64748b; }}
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
  .tele-screen {{
    height: 126px;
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
  .tele-line {{
    padding: 2px 6px;
    border-radius: 5px;
    transition: background 0.15s ease;
  }}
  .tele-line.now {{
    background: rgba(124, 58, 237, 0.28);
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
      <div class="field" style="max-width:140px;">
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
    <div class="slider-box">
      <div class="slider-meta"><span>Tempo (BPM)</span><strong id="bpmVal">142</strong></div>
      <input id="bpmSlider" type="range" min="65" max="165" value="142" />
    </div>
    <div class="slider-box">
      <div class="slider-meta"><span>Swing Pocket</span><strong id="swingVal">12%</strong></div>
      <input id="swingSlider" type="range" min="0" max="35" value="12" />
    </div>
    <div class="slider-box">
      <div class="slider-meta"><span>Master Volume</span><strong id="volVal">80%</strong></div>
      <input id="volSlider" type="range" min="10" max="100" value="80" />
    </div>
  </div>

  <div class="viz-row">
    <canvas id="viz" width="760" height="76"></canvas>
    <div class="status-badge">
      <div id="stepReadout" class="big">READY</div>
      <div id="dnaReadout" class="sub">Bar 1 · Beat 1</div>
    </div>
  </div>

  {seq_section}

  <div class="tele-box">
    <div class="tele-bar">
      <span><strong>BPM-Synced Lyric Teleprompter</strong> (highlights every 2 bars while playing)</span>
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
let analyser = null;
let noiseBuffer = null;

let isPlaying = false;
let countInRemaining = 0;
let currentStep = 0;
let barCount = 0;
let nextNoteTime = 0;
let timerId = null;

let bpm = CFG.defaultBpm;
let swing = 12;
let masterVol = 0.80;
let tripletHats = true;
let activeKey = CFG.defaultKey;
let activeDrum = CFG.defaultDrum;
let activeMelody = CFG.defaultMelody;
let teleFontSize = 16;

let state = {{
  kick: [], snare: [], hat: [], bass: [], chord: [],
  bass_notes: [], chord_roots: [], voice: "strings",
  muted: {{ kick: false, snare: false, hat: false, bass: false, chord: false }}
}};

const drumSel = document.getElementById("drumSelect");
const melodySel = document.getElementById("melodySelect");
const keySel = document.getElementById("keySelect");
const bpmSlider = document.getElementById("bpmSlider");
const bpmVal = document.getElementById("bpmVal");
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

let teleLines = [];

function initSelects() {{
  Object.keys(CFG.drums).forEach(k => {{
    const o = document.createElement("option");
    o.value = k; o.textContent = k;
    if (k === activeDrum) o.selected = true;
    drumSel.appendChild(o);
  }});
  Object.keys(CFG.melodies).forEach(k => {{
    const o = document.createElement("option");
    o.value = k; o.textContent = k;
    if (k === activeMelody) o.selected = true;
    melodySel.appendChild(o);
  }});
  Object.keys(CFG.keys).forEach(k => {{
    const o = document.createElement("option");
    o.value = k; o.textContent = k;
    if (k === activeKey) o.selected = true;
    keySel.appendChild(o);
  }});
}}

function renderTeleprompter() {{
  teleScreen.innerHTML = "";
  const rawLines = String(CFG.teleprompterText || "").split(/\\r?\\n/).filter(l => l.trim().length > 0);
  teleLines = rawLines.length ? rawLines : ["Ready to spit — load lyrics from Bars & Rhymes."];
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
  }}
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
    lbl.appendChild(nameSpan);
    lbl.appendChild(muteBtn);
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

function ensureAudio() {{
  if (!audioCtx) {{
    const AC = window.AudioContext || window.webkitAudioContext;
    audioCtx = new AC();
    masterGain = audioCtx.createGain();
    masterGain.gain.value = masterVol;

    const comp = audioCtx.createDynamicsCompressor();
    comp.threshold.value = -10;
    comp.knee.value = 12;
    comp.ratio.value = 6;
    comp.attack.value = 0.003;
    comp.release.value = 0.14;

    analyser = audioCtx.createAnalyser();
    analyser.fftSize = 128;

    masterGain.connect(comp);
    comp.connect(analyser);
    analyser.connect(audioCtx.destination);

    // Pre-build noise buffer for snare & hi-hat
    const len = audioCtx.sampleRate * 0.6;
    noiseBuffer = audioCtx.createBuffer(1, len, audioCtx.sampleRate);
    const data = noiseBuffer.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
  }}
  if (audioCtx.state === "suspended") audioCtx.resume();
  // iOS Safari unlock: fire a 1-sample silent buffer synchronously inside user gesture
  try {{
    const silent = audioCtx.createBuffer(1, 1, audioCtx.sampleRate);
    const s = audioCtx.createBufferSource();
    s.buffer = silent;
    s.connect(audioCtx.destination);
    s.start(0);
  }} catch (e) {{}}
}}

function midiToFreq(m) {{
  return 440 * Math.pow(2, (m - 69) / 12);
}}

function playMetronome(time, accent) {{
  const osc = audioCtx.createOscillator();
  const g = audioCtx.createGain();
  osc.type = "triangle";
  osc.frequency.setValueAtTime(accent ? 1320 : 880, time);
  g.gain.setValueAtTime(0.28, time);
  g.gain.exponentialRampToValueAtTime(0.001, time + 0.07);
  osc.connect(g); g.connect(masterGain);
  osc.start(time); osc.stop(time + 0.08);
}}

function playKick(time) {{
  const osc = audioCtx.createOscillator();
  const g = audioCtx.createGain();
  osc.type = "sine";
  osc.frequency.setValueAtTime(155, time);
  osc.frequency.exponentialRampToValueAtTime(44, time + 0.09);
  g.gain.setValueAtTime(1.0, time);
  g.gain.exponentialRampToValueAtTime(0.001, time + 0.34);
  osc.connect(g); g.connect(masterGain);
  osc.start(time); osc.stop(time + 0.36);
}}

function playSnare(time) {{
  const src = audioCtx.createBufferSource();
  src.buffer = noiseBuffer;
  const filt = audioCtx.createBiquadFilter();
  filt.type = "highpass";
  filt.frequency.value = 1400;
  const g = audioCtx.createGain();
  g.gain.setValueAtTime(0.55, time);
  g.gain.exponentialRampToValueAtTime(0.001, time + 0.16);
  src.connect(filt); filt.connect(g); g.connect(masterGain);
  src.start(time); src.stop(time + 0.17);

  const body = audioCtx.createOscillator();
  const bg = audioCtx.createGain();
  body.type = "triangle";
  body.frequency.setValueAtTime(210, time);
  body.frequency.exponentialRampToValueAtTime(115, time + 0.08);
  bg.gain.setValueAtTime(0.4, time);
  bg.gain.exponentialRampToValueAtTime(0.001, time + 0.10);
  body.connect(bg); bg.connect(masterGain);
  body.start(time); body.stop(time + 0.11);
}}

function playHat(time, gainScale) {{
  const src = audioCtx.createBufferSource();
  src.buffer = noiseBuffer;
  const filt = audioCtx.createBiquadFilter();
  filt.type = "highpass";
  filt.frequency.value = 6800;
  const g = audioCtx.createGain();
  g.gain.setValueAtTime(0.24 * (gainScale || 1), time);
  g.gain.exponentialRampToValueAtTime(0.001, time + 0.05);
  src.connect(filt); filt.connect(g); g.connect(masterGain);
  src.start(time); src.stop(time + 0.055);
}}

function playBass808(time, step, stepDur) {{
  const root = (CFG.keys[activeKey] || 48) - 12;
  const semi = state.bass_notes[step] || 0;
  const freq = midiToFreq(root + semi);
  const osc = audioCtx.createOscillator();
  const sub = audioCtx.createOscillator();
  const filt = audioCtx.createBiquadFilter();
  const g = audioCtx.createGain();

  osc.type = "triangle";
  sub.type = "sine";
  filt.type = "lowpass";
  filt.frequency.value = state.voice === "glide" ? 420 : 280;

  if (state.voice === "glide" && semi > 0) {{
    osc.frequency.setValueAtTime(midiToFreq(root), time);
    osc.frequency.exponentialRampToValueAtTime(freq, time + Math.min(0.11, stepDur * 0.8));
    sub.frequency.setValueAtTime(midiToFreq(root), time);
    sub.frequency.exponentialRampToValueAtTime(freq, time + Math.min(0.11, stepDur * 0.8));
  }} else {{
    osc.frequency.setValueAtTime(freq, time);
    sub.frequency.setValueAtTime(freq, time);
  }}

  const dur = Math.max(0.28, stepDur * 2.4);
  g.gain.setValueAtTime(0.001, time);
  g.gain.linearRampToValueAtTime(0.65, time + 0.015);
  g.gain.exponentialRampToValueAtTime(0.001, time + dur);

  osc.connect(filt); sub.connect(filt); filt.connect(g); g.connect(masterGain);
  osc.start(time); sub.start(time);
  osc.stop(time + dur + 0.03); sub.stop(time + dur + 0.03);
}}

function playChord(time, step, stepDur) {{
  const root = (CFG.keys[activeKey] || 48) + 12 + (state.chord_roots[step] || 0);
  const intervals = [0, 3, 7]; // dark minor triad
  const voice = state.voice;
  const dur = voice === "strings" || voice === "pad" ? Math.max(0.75, stepDur * 6) : Math.max(0.25, stepDur * 2.2);

  const filt = audioCtx.createBiquadFilter();
  filt.type = "lowpass";
  filt.frequency.setValueAtTime(voice === "strings" ? 1900 : (voice === "piano" ? 2600 : 1400), time);
  if (voice === "piano") filt.frequency.exponentialRampToValueAtTime(650, time + dur);

  const g = audioCtx.createGain();
  const attack = voice === "strings" ? 0.14 : (voice === "pad" ? 0.22 : 0.01);
  const peak = voice === "strings" ? 0.17 : (voice === "piano" ? 0.22 : 0.16);
  g.gain.setValueAtTime(0.001, time);
  g.gain.linearRampToValueAtTime(peak, time + attack);
  g.gain.exponentialRampToValueAtTime(0.001, time + dur);

  filt.connect(g); g.connect(masterGain);

  intervals.forEach((iv, idx) => {{
    const osc = audioCtx.createOscillator();
    osc.type = voice === "strings" ? "sawtooth" : (voice === "piano" ? "triangle" : "sawtooth");
    osc.frequency.setValueAtTime(midiToFreq(root + iv), time);
    if (voice === "strings" || voice === "pad") {{
      osc.detune.value = (idx - 1) * 7;
    }}
    osc.connect(filt);
    osc.start(time);
    osc.stop(time + dur + 0.04);
  }});
}}

function scheduleStep(step, time, stepDur) {{
  if (countInRemaining > 0) {{
    if (step % 4 === 0) {{
      playMetronome(time, countInRemaining === 4);
      const beatNum = 5 - countInRemaining;
      const delayMs = Math.max(0, (time - audioCtx.currentTime) * 1000);
      setTimeout(() => {{
        stepReadout.textContent = "COUNT " + beatNum;
        dnaReadout.textContent = "Get Ready...";
      }}, delayMs);
      countInRemaining--;
    }}
    return;
  }}

  if (state.kick[step] && !state.muted.kick) playKick(time);
  if (state.snare[step] && !state.muted.snare) playSnare(time);
  if (state.hat[step] && !state.muted.hat) {{
    playHat(time, 1.0);
    if (tripletHats && (step === 6 || step === 14)) {{
      playHat(time + stepDur / 3, 0.7);
      playHat(time + (2 * stepDur) / 3, 0.85);
    }}
  }}
  if (state.bass[step] && !state.muted.bass) playBass808(time, step, stepDur);
  if (state.chord[step] && !state.muted.chord) playChord(time, step, stepDur);

  const curBar = barCount + 1;
  const curBeat = Math.floor(step / 4) + 1;
  const delayMs = Math.max(0, (time - audioCtx.currentTime) * 1000);
  setTimeout(() => {{
    if (!isPlaying) return;
    stepReadout.textContent = "STEP " + (step + 1);
    dnaReadout.textContent = "Bar " + curBar + " · Beat " + curBeat;
    if (gridEl) {{
      gridEl.querySelectorAll(".pad.current").forEach(p => p.classList.remove("current"));
      gridEl.querySelectorAll('.pad[data-step="' + step + '"]').forEach(p => p.classList.add("current"));
    }}
    if (step === 0 && (curBar - 1) % 2 === 0) {{
      highlightTeleLine(Math.floor((curBar - 1) / 2));
    }}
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
  currentStep = 0;
  barCount = 0;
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
  if (gridEl) gridEl.querySelectorAll(".pad.current").forEach(p => p.classList.remove("current"));
}}

function drawVisualizer() {{
  requestAnimationFrame(drawVisualizer);
  const w = canvas.width, h = canvas.height;
  ctx2d.fillStyle = "#07090e";
  ctx2d.fillRect(0, 0, w, h);

  if (!analyser || !isPlaying) {{
    // Subtle idle horizon line
    ctx2d.strokeStyle = "#1f2937";
    ctx2d.lineWidth = 2;
    ctx2d.beginPath();
    ctx2d.moveTo(0, h / 2);
    ctx2d.lineTo(w, h / 2);
    ctx2d.stroke();
    return;
  }}

  const bins = analyser.frequencyBinCount;
  const freq = new Uint8Array(bins);
  analyser.getByteFrequencyData(freq);

  const barW = (w / bins) * 0.85;
  const gap = (w / bins) * 0.15;
  for (let i = 0; i < bins; i++) {{
    const v = freq[i] / 255;
    const bh = Math.max(3, v * (h - 10));
    const grad = ctx2d.createLinearGradient(0, h, 0, h - bh);
    grad.addColorStop(0, "#7c3aed");
    grad.addColorStop(0.65, "#f97316");
    grad.addColorStop(1, "#fde047");
    ctx2d.fillStyle = grad;
    ctx2d.fillRect(i * (barW + gap), h - bh, barW, bh);
  }}
}}

// Event wiring
drumSel.addEventListener("change", e => loadDrumDNA(e.target.value, true));
melodySel.addEventListener("change", e => loadMelodyDNA(e.target.value));
keySel.addEventListener("change", e => {{ activeKey = e.target.value; }});
bpmSlider.addEventListener("input", e => {{
  bpm = Number(e.target.value);
  bpmVal.textContent = String(bpm);
}});
swingSlider.addEventListener("input", e => {{
  swing = Number(e.target.value);
  swingVal.textContent = swing + "%";
}});
volSlider.addEventListener("input", e => {{
  masterVol = Number(e.target.value) / 100;
  volVal.textContent = e.target.value + "%";
  if (masterGain) masterGain.gain.value = masterVol;
}});
chkTriplet.addEventListener("change", e => {{ tripletHats = e.target.checked; }});
btnPlay.addEventListener("click", () => isPlaying ? stopPlayback() : startPlayback(false));
btnCountIn.addEventListener("click", () => startPlayback(true));

const btnFill = document.getElementById("btnFill");
if (btnFill) btnFill.addEventListener("click", () => {{
  for (let s = 12; s < 16; s++) {{
    state.hat[s] = Math.random() > 0.25 ? 1 : 0;
    state.kick[s] = (s === 14 && Math.random() > 0.4) ? 1 : state.kick[s];
  }}
  buildGrid();
}});
const btnReset = document.getElementById("btnReset");
if (btnReset) btnReset.addEventListener("click", () => {{
  loadDrumDNA(activeDrum, false);
  loadMelodyDNA(activeMelody);
}});
const btnClear = document.getElementById("btnClear");
if (btnClear) btnClear.addEventListener("click", () => {{
  ["kick", "snare", "hat", "bass", "chord"].forEach(t => {{ state[t] = new Array(16).fill(0); }});
  buildGrid();
}});
document.getElementById("btnTeleReset").addEventListener("click", () => {{
  teleScreen.scrollTop = 0;
  highlightTeleLine(0);
}});
document.getElementById("btnFontUp").addEventListener("click", () => {{
  teleFontSize = Math.min(26, teleFontSize + 2);
  teleScreen.style.fontSize = teleFontSize + "px";
}});
document.getElementById("btnFontDown").addEventListener("click", () => {{
  teleFontSize = Math.max(12, teleFontSize - 2);
  teleScreen.style.fontSize = teleFontSize + "px";
}});

// Boot
initSelects();
loadDrumDNA(activeDrum, false);
bpm = CFG.defaultBpm;
bpmSlider.value = String(bpm);
bpmVal.textContent = String(bpm);
loadMelodyDNA(activeMelody);
renderTeleprompter();
drawVisualizer();
</script>
</body>
</html>"""
    return html
