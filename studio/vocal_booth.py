"""Web Audio Pro Vocal FX Rack v3: Scale-Lock Auto-Tune DSP, Custom Beat Import, Pocket Nudge & Master WAV Bounce."""

from __future__ import annotations

import base64
import io
import json
import struct
import wave
from typing import Any

from studio.beat_engine import DRUM_PRESETS, KEY_ROOT_MIDI, KIT_VOICINGS, MELODY_PRESETS
from studio.billing import FREE_AUTOTUNE_PREVIEW_SECONDS

PREFERRED_RECORDER_MIMES: tuple[str, ...] = (
    "audio/mp4",
    "audio/aac",
    "audio/webm",
)


def inspect_vocal_bytes(raw_bytes: bytes, filename: str = "") -> dict[str, Any]:
    """Inspect uploaded/recorded vocal audio bytes (WAV/MP4/AAC/WEBM) for validity & non-silence."""
    if not raw_bytes or len(raw_bytes) < 64:
        return {"ok": False, "format": "unknown", "peak": 0.0, "reason": "Audio capture was empty."}

    header = raw_bytes[:16]
    ext = (filename.rsplit(".", 1)[-1].lower() if "." in filename else "")
    fmt = "unknown"
    if header.startswith(b"RIFF") and header[8:12] == b"WAVE":
        fmt = "audio/wav"
    elif header[4:8] == b"ftyp" or ext in ("mp4", "m4a"):
        fmt = "audio/mp4"
    elif header[:2] in (b"\xff\xf1", b"\xff\xf9") or ext == "aac":
        fmt = "audio/aac"
    elif header.startswith(b"\x1a\x45\xdf\xa3") or ext == "webm":
        fmt = "audio/webm"
    elif header.startswith(b"ID3") or header[:2] == b"\xff\xfb" or ext == "mp3":
        fmt = "audio/mpeg"

    peak = 1.0
    duration_s: float | None = None
    if fmt == "audio/wav":
        try:
            with wave.open(io.BytesIO(raw_bytes), "rb") as wf:
                nframes = wf.getnframes()
                sr = wf.getframerate() or 44100
                sampwidth = wf.getsampwidth()
                duration_s = round(nframes / float(sr), 2)
                frames = wf.readframes(min(nframes, sr * 20))
                if sampwidth == 2 and frames:
                    count = len(frames) // 2
                    samples = struct.unpack(f"<{count}h", frames[: count * 2])
                    peak = max((abs(s) for s in samples), default=0) / 32768.0
                    if peak < 0.0005:
                        return {
                            "ok": False,
                            "format": fmt,
                            "peak": peak,
                            "duration_s": duration_s,
                            "reason": "Recording appears silent — check iPhone microphone permission or headphones.",
                        }
        except Exception:
            pass

    return {
        "ok": fmt != "unknown" or len(raw_bytes) > 256,
        "format": fmt,
        "peak": round(float(peak), 4),
        "duration_s": duration_s,
        "reason": "OK",
    }

# Pure-JS YIN pitch detector + consonant-safe Hann overlap-add Scale-Lock pitch correction.
# Exported as a constant so Node.js unit tests can directly verify real DSP pitch shifting!
AUTOTUNE_DSP_JS = r"""
const MINOR_INTERVALS = [0, 2, 3, 5, 7, 8, 10];
const CHROMATIC_INTERVALS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11];

function detectPitchYIN(frame, sampleRate, minHz, maxHz) {
  const n = frame.length;
  const maxLag = Math.min(Math.floor(sampleRate / minHz), Math.floor(n / 2));
  const minLag = Math.max(8, Math.floor(sampleRate / maxHz));
  if (maxLag <= minLag) return 0;

  let energy = 0;
  for (let i = 0; i < n; i++) energy += frame[i] * frame[i];
  const rms = Math.sqrt(energy / n);
  if (rms < 0.008) return 0;

  const diff = new Float32Array(maxLag + 1);
  for (let tau = minLag; tau <= maxLag; tau++) {
    let sum = 0;
    const limit = n - tau;
    for (let j = 0; j < limit; j++) {
      const d = frame[j] - frame[j + tau];
      sum += d * d;
    }
    diff[tau] = sum;
  }

  const cmndf = new Float32Array(maxLag + 1);
  cmndf[0] = 1;
  let runningSum = 0;
  let bestTau = -1;
  let bestVal = 1.0;

  for (let tau = 1; tau <= maxLag; tau++) {
    runningSum += diff[tau];
    cmndf[tau] = runningSum > 0 ? (diff[tau] * tau) / runningSum : 1.0;
  }

  // Standard YIN step 4: pick the FIRST local minimum below threshold (avoids octave sub-harmonic locks)
  const threshold = 0.16;
  for (let tau = minLag; tau <= maxLag; tau++) {
    if (cmndf[tau] < threshold) {
      while (tau + 1 <= maxLag && cmndf[tau + 1] < cmndf[tau]) tau++;
      bestTau = tau;
      bestVal = cmndf[tau];
      break;
    }
    if (cmndf[tau] < bestVal) {
      bestVal = cmndf[tau];
      bestTau = tau;
    }
  }

  if (bestTau < minLag || bestVal > 0.24) return 0;

  // Parabolic interpolation around bestTau for sub-sample accuracy
  let refinedTau = bestTau;
  if (bestTau > minLag && bestTau < maxLag) {
    const s0 = cmndf[bestTau - 1], s1 = cmndf[bestTau], s2 = cmndf[bestTau + 1];
    const denom = 2 * (s0 - 2 * s1 + s2);
    if (Math.abs(denom) > 1e-9) refinedTau = bestTau + (s0 - s2) / denom;
  }
  return sampleRate / refinedTau;
}

function snapMidiToScale(midiFloat, rootPitchClass, isChromatic) {
  const allowed = isChromatic ? CHROMATIC_INTERVALS : MINOR_INTERVALS;
  const baseOct = Math.floor(midiFloat / 12) * 12;
  let bestNote = Math.round(midiFloat);
  let bestDist = 999;
  for (let octOff = -12; octOff <= 12; octOff += 12) {
    for (let i = 0; i < allowed.length; i++) {
      const cand = baseOct + octOff + ((rootPitchClass + allowed[i]) % 12);
      const dist = Math.abs(cand - midiFloat);
      if (dist < bestDist) {
        bestDist = dist;
        bestNote = cand;
      }
    }
  }
  return bestNote;
}

function applyScaleLockAutoTune(samples, sampleRate, rootPitchClass, strength, isChromatic, maxSeconds) {
  const len = samples.length;
  if (strength <= 0.01 || len < 2048) return new Float32Array(samples);
  const processLen = (maxSeconds && maxSeconds > 0) ? Math.min(len, Math.floor(maxSeconds * sampleRate)) : len;

  // Step 1: Analyze voiced pitch contour f0(t) on a 256-sample grid
  const anaWin = 1024;
  const anaHop = 256;
  const numFrames = Math.ceil(processLen / anaHop);
  const f0Track = new Float32Array(numFrames);
  const ratioTrack = new Float32Array(numFrames);
  const frame = new Float32Array(anaWin);
  let smoothRatio = 1.0;
  const alpha = strength >= 0.95 ? 0.88 : (strength >= 0.7 ? 0.55 : 0.30);

  for (let fi = 0; fi < numFrames; fi++) {
    const start = Math.min(processLen - anaWin, fi * anaHop);
    if (start < 0) { ratioTrack[fi] = 1.0; continue; }
    for (let i = 0; i < anaWin; i++) frame[i] = samples[start + i];
    const f0 = detectPitchYIN(frame, sampleRate, 78, 520);
    f0Track[fi] = f0;

    let targetRatio = 1.0;
    if (f0 > 0) {
      const midi = 69 + 12 * Math.log2(f0 / 440.0);
      const nearest = snapMidiToScale(midi, rootPitchClass, isChromatic);
      const correctedMidi = midi + strength * (nearest - midi);
      targetRatio = Math.max(0.84, Math.min(1.19, Math.pow(2, (correctedMidi - midi) / 12.0)));
    }
    smoothRatio = smoothRatio * (1 - alpha) + targetRatio * alpha;
    ratioTrack[fi] = f0 > 0 ? smoothRatio : 1.0;
  }

  // Step 2: Pitch-Synchronous Overlap-Add (TD-PSOLA) synthesis
  // Spaces 2-period Hann grains at target period T_out = T_in / ratio while preserving vocal formants.
  const out = new Float32Array(len);
  const norm = new Float32Array(len);
  let synPos = 0.0;

  while (synPos < processLen) {
    const fi = Math.min(numFrames - 1, Math.floor(synPos / anaHop));
    const f0 = f0Track[fi];
    const ratio = ratioTrack[fi];

    if (f0 <= 0 || Math.abs(ratio - 1.0) < 0.002) {
      const segLen = Math.min(anaHop, processLen - Math.floor(synPos));
      const base = Math.floor(synPos);
      for (let i = 0; i < segLen; i++) {
        out[base + i] += samples[base + i];
        norm[base + i] += 1.0;
      }
      synPos += segLen;
      continue;
    }

    const periodIn = sampleRate / f0;
    const periodOut = periodIn / ratio;
    const halfWin = Math.max(32, Math.round(periodIn));

    let anaCenter = Math.round(synPos);
    const searchRad = Math.min(Math.floor(periodIn * 0.5), 160);
    let bestPeak = anaCenter;
    let bestAmp = -1e9;
    const sLo = Math.max(0, anaCenter - searchRad);
    const sHi = Math.min(processLen - 1, anaCenter + searchRad);
    for (let k = sLo; k <= sHi; k++) {
      if (samples[k] > bestAmp) {
        bestAmp = samples[k];
        bestPeak = k;
      }
    }
    anaCenter = bestPeak;

    const dstCenter = Math.round(synPos);
    for (let k = -halfWin; k <= halfWin; k++) {
      const srcIdx = anaCenter + k;
      const dstIdx = dstCenter + k;
      if (srcIdx >= 0 && srcIdx < processLen && dstIdx >= 0 && dstIdx < processLen) {
        const w = 0.5 * (1 + Math.cos((Math.PI * k) / halfWin));
        out[dstIdx] += samples[srcIdx] * w;
        norm[dstIdx] += w;
      }
    }
    synPos += Math.max(24, periodOut);
  }

  for (let i = 0; i < len; i++) {
    if (i < processLen && norm[i] > 1e-4) out[i] = Math.max(-1, Math.min(1, out[i] / norm[i]));
    else out[i] = samples[i];
  }
  return out;
}

// Fixed-interval pitch shift (TD-PSOLA, formant-friendly, duration preserved)
function applyFixedPitchShift(samples, sampleRate, semitones, maxSeconds) {
  const len = samples.length;
  if (Math.abs(semitones) < 0.01 || len < 2048) return new Float32Array(samples);
  const ratio = Math.pow(2, semitones / 12.0);
  const processLen = (maxSeconds && maxSeconds > 0) ? Math.min(len, Math.floor(maxSeconds * sampleRate)) : len;
  const anaWin = 1024;
  const anaHop = 256;
  const numFrames = Math.ceil(processLen / anaHop);
  const f0Track = new Float32Array(numFrames);
  const frame = new Float32Array(anaWin);
  for (let fi = 0; fi < numFrames; fi++) {
    const start = Math.min(processLen - anaWin, fi * anaHop);
    if (start < 0) continue;
    for (let i = 0; i < anaWin; i++) frame[i] = samples[start + i];
    f0Track[fi] = detectPitchYIN(frame, sampleRate, 70, 600);
  }

  const out = new Float32Array(len);
  const norm = new Float32Array(len);
  let synPos = 0.0;
  while (synPos < processLen) {
    const fi = Math.min(numFrames - 1, Math.floor(synPos / anaHop));
    const f0 = f0Track[fi];
    if (f0 <= 0) {
      const segLen = Math.min(anaHop, processLen - Math.floor(synPos));
      const base = Math.floor(synPos);
      for (let i = 0; i < segLen; i++) {
        out[base + i] += samples[base + i];
        norm[base + i] += 1.0;
      }
      synPos += segLen;
      continue;
    }
    const periodIn = sampleRate / f0;
    const periodOut = periodIn / ratio;
    const halfWin = Math.max(32, Math.round(periodIn));
    let anaCenter = Math.round(synPos);
    const searchRad = Math.min(Math.floor(periodIn * 0.5), 200);
    let bestPeak = anaCenter;
    let bestAmp = -1e9;
    const sLo = Math.max(0, anaCenter - searchRad);
    const sHi = Math.min(processLen - 1, anaCenter + searchRad);
    for (let k = sLo; k <= sHi; k++) {
      if (samples[k] > bestAmp) { bestAmp = samples[k]; bestPeak = k; }
    }
    anaCenter = bestPeak;
    const dstCenter = Math.round(synPos);
    for (let k = -halfWin; k <= halfWin; k++) {
      const srcIdx = anaCenter + k;
      const dstIdx = dstCenter + k;
      if (srcIdx >= 0 && srcIdx < processLen && dstIdx >= 0 && dstIdx < processLen) {
        const w = 0.5 * (1 + Math.cos((Math.PI * k) / halfWin));
        out[dstIdx] += samples[srcIdx] * w;
        norm[dstIdx] += w;
      }
    }
    synPos += Math.max(24, periodOut);
  }
  for (let i = 0; i < len; i++) {
    if (i < processLen && norm[i] > 1e-4) out[i] = Math.max(-1, Math.min(1, out[i] / norm[i]));
    else out[i] = samples[i];
  }
  return out;
}
"""


def _safe_json_for_script(payload: Any) -> str:
    return json.dumps(payload).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def encode_audio_b64(raw_bytes: bytes) -> str:
    """Base64-encode audio bytes for safe browser Web Audio decoding."""
    return base64.b64encode(raw_bytes).decode("ascii")


def vocal_fx_player_html(
    *,
    wav_b64: str,
    take_label: str = "Take 1",
    bpm: int = 140,
    drum_dna: str = "Aussie / UK Drill",
    melody_dna: str = "Dark Operatic Strings",
    kit_voicing: str = "Heavy 808 Studio",
    key_name: str = "C Minor",
    custom_beat_b64: str = "",
    custom_beat_name: str = "",
    is_pro: bool = True,
) -> str:
    """Return a zero-CDN Pro Vocal FX + Scale-Lock Auto-Tune + Beat Mix Player with Master WAV Export."""
    drum = DRUM_PRESETS.get(drum_dna, DRUM_PRESETS["Aussie / UK Drill"])
    melody = MELODY_PRESETS.get(melody_dna, MELODY_PRESETS["Dark Operatic Strings"])
    kit = KIT_VOICINGS.get(kit_voicing, KIT_VOICINGS["Heavy 808 Studio"])
    root_midi = KEY_ROOT_MIDI.get(key_name, 48)

    cfg = {
        "wavB64": wav_b64,
        "takeLabel": str(take_label or "Take 1"),
        "bpm": max(65, min(165, int(bpm))),
        "drum": drum,
        "melody": melody,
        "kit": kit,
        "keyName": key_name,
        "rootMidi": root_midi,
        "keys": KEY_ROOT_MIDI,
        "customBeatB64": custom_beat_b64 or "",
        "customBeatName": str(custom_beat_name or ""),
        "isPro": bool(is_pro),
        "freeAutoTuneSec": float(FREE_AUTOTUNE_PREVIEW_SECONDS),
        "preferredMimes": list(PREFERRED_RECORDER_MIMES),
    }
    cfg_json = _safe_json_for_script(cfg)

    bounce_btn_label = "Bounce Master Mix (.WAV)" if is_pro else "🔒 Master Mix .WAV (Rocket Pro)"
    bounce_disabled = "" if is_pro else "disabled"

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<style>
  :root {{
    --bg: #0b0e14;
    --panel: #141923;
    --panel2: #1c2434;
    --border: #283246;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --accent: #7c3aed;
    --orange: #f97316;
    --green: #10b981;
  }}
  * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
  body {{
    margin: 0;
    padding: 8px;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    touch-action: manipulation;
  }}
  .rack {{
    background: linear-gradient(180deg, #161c29 0%, #10151f 100%);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }}
  .top {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }}
  .title {{ font-size: 14px; font-weight: 800; letter-spacing: 0.02em; }}
  .sub {{ font-size: 12px; color: var(--muted); }}
  .btn-row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .btn {{
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--text);
    border-radius: 9px;
    padding: 10px 14px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }}
  .btn-play {{ background: linear-gradient(135deg, var(--accent), #6d28d9); border-color: #8b5cf6; }}
  .btn-mix {{ background: linear-gradient(135deg, #c2410c, #ea580c); border-color: #fb923c; }}
  .btn-bounce {{ background: linear-gradient(135deg, #059669, #047857); border-color: #34d399; }}
  .btn-bounce:disabled {{ opacity: 0.55; cursor: not-allowed; background: #1f2937; border-color: #374151; }}
  .btn.playing {{ background: linear-gradient(135deg, #dc2626, #b91c1c); border-color: #ef4444; }}
  canvas#meter {{
    width: 100%;
    height: 58px;
    background: #07090e;
    border: 1px solid var(--border);
    border-radius: 10px;
    display: block;
  }}
  .fx-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 10px;
  }}
  .knob-card {{
    background: rgba(11, 14, 20, 0.65);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}
  .knob-card.tune-card {{
    border-color: rgba(124, 58, 237, 0.55);
    background: rgba(124, 58, 237, 0.10);
  }}
  .knob-head {{
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--muted);
  }}
  .knob-head strong {{ color: var(--text); }}
  select, input[type="range"] {{ width: 100%; }}
  select {{
    background: var(--panel2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 7px 8px;
    font-size: 12px;
    font-weight: 600;
  }}
  .check-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }}
  .check-pill input {{ accent-color: var(--orange); }}
  .status-line {{ font-size: 11px; color: #93c5fd; min-height: 16px; }}
</style>
</head>
<body>
<div class="rack">
  <div class="top">
    <div>
      <div id="takeTitle" class="title"></div>
      <div id="beatSourceSub" class="sub"></div>
    </div>
    <div class="btn-row">
      <button id="btnPlayMix" class="btn btn-mix" type="button">Play Beat + Vocal</button>
      <button id="btnPlayFx" class="btn btn-play" type="button">Vocal Solo FX</button>
      <button id="btnBounceMix" class="btn btn-bounce" type="button" {bounce_disabled}>{bounce_btn_label}</button>
    </div>
  </div>

  <canvas id="meter" width="720" height="58"></canvas>

  <div class="fx-grid">
    <div class="knob-card tune-card" title="Locks your singing/rap pitch to the active musical scale and applies creative Voice Changers (baked into Master .WAV)">
      <div class="knob-head"><span>Auto-Tune &amp; Voice FX ⓘ</span><strong id="tuneBadge">OFF</strong></div>
      <select id="tuneMode">
        <option value="0" selected>Off (Raw Natural)</option>
        <option value="0.45">Subtle Studio Polish (45%)</option>
        <option value="0.80">Modern Melodic Rap (80%)</option>
        <option value="1.00">Hard Auto-Tune ("Cher / Travis" 100%)</option>
      </select>
      <select id="tuneScale">
        <option value="active" selected>Lock to Active Key</option>
        <option value="chromatic">Chromatic (All 12 Notes)</option>
      </select>
      <select id="voiceFx">
        <option value="natural" selected>Voice: Natural Lead</option>
        <option value="studio_air">Voice: $1k Studio Mic Enhancer</option>
        <option value="deep_drill">Voice: Deep Drill / Chopped (-4 st)</option>
        <option value="harmonizer">Voice: Hook Harmonizer (+3rd Stack)</option>
        <option value="vocoder">Voice: Robot / Vocoder FX</option>
      </select>
    </div>

    <div class="knob-card" title="Adds room echo around your voice (Dry Booth = tight rap, Studio Plate = classic pop/rap, Opera Hall = huge cinematic reverb)">
      <div class="knob-head"><span>Studio Space ⓘ</span><strong id="revVal">28%</strong></div>
      <select id="roomSelect">
        <option value="booth">Dry Booth (0.4s)</option>
        <option value="plate" selected>Studio Plate (1.3s)</option>
        <option value="opera">Opera Hall (2.6s)</option>
      </select>
      <input id="revSlider" type="range" min="0" max="85" value="28" />
    </div>

    <div class="knob-card" title="Adds a rhythmic echo synced automatically to your song's BPM">
      <div class="knob-head"><span>BPM Slap Delay ⓘ</span><strong id="delVal">18%</strong></div>
      <select id="delaySub">
        <option value="0.5" selected>1/8 Note Sync</option>
        <option value="1.0">1/4 Note Echo</option>
        <option value="0.75">Dotted 1/8 Throw</option>
      </select>
      <input id="delSlider" type="range" min="0" max="60" value="18" />
    </div>

    <div class="knob-card">
      <div class="knob-head"><span>Vocal Tone &amp; Width</span><strong id="gainVal">105%</strong></div>
      <label class="check-pill">
        <input id="chkEq" type="checkbox" checked />
        <span>Clarity EQ + Punch Comp</span>
      </label>
      <label class="check-pill">
        <input id="chkDouble" type="checkbox" />
        <span>Wide Hook Doubler</span>
      </label>
      <label class="check-pill">
        <input id="chkRadio" type="checkbox" />
        <span>Radio / Intro Filter</span>
      </label>
      <input id="gainSlider" type="range" min="40" max="160" value="105" />
    </div>

    <div class="knob-card" title="Controls how loud the beat plays behind your voice, and nudges your vocal earlier (-) or later (+) to fix Bluetooth AirPods lag">
      <div class="knob-head"><span>Beat Bed Level ⓘ</span><strong id="beatVal">62%</strong></div>
      <input id="beatSlider" type="range" min="0" max="100" value="62" />
      <div class="knob-head"><span>Headphone / AirPods Sync Offset ⓘ</span><strong id="nudgeVal">0 ms</strong></div>
      <input id="nudgeSlider" type="range" min="-250" max="250" step="5" value="0" />
    </div>
  </div>
  <div id="statusLine" class="status-line"></div>
</div>

<script>
const CFG = {cfg_json};
{AUTOTUNE_DSP_JS}

function detectSupportedRecorderMime() {{
  if (typeof MediaRecorder === "undefined" || typeof MediaRecorder.isTypeSupported !== "function") {{
    return "audio/wav";
  }}
  const candidates = CFG.preferredMimes || ["audio/mp4", "audio/aac", "audio/webm"];
  for (let i = 0; i < candidates.length; i++) {{
    if (MediaRecorder.isTypeSupported(candidates[i])) return candidates[i];
  }}
  return "audio/wav";
}}

const DETECTED_MIME = detectSupportedRecorderMime();
document.getElementById("takeTitle").textContent = "Pro Vocal FX + Auto-Tune Rack · " + CFG.takeLabel;
document.getElementById("beatSourceSub").textContent = (CFG.customBeatB64
  ? ("Backing: Custom Upload (" + (CFG.customBeatName || "Uploaded Beat") + ") · Scale: " + CFG.keyName)
  : ("Backing: Beat Lab (" + CFG.bpm + " BPM · " + CFG.keyName + ")")) + " · iOS/Web Codec: " + DETECTED_MIME;

let actx = null;
let decodedVocal = null;
let decodedCustomBeat = null;
let tunedCacheKey = "";
let tunedVocalBuf = null;
let activeVocalSrc = null;
let activeBeatSrc = null;
let analyser = null;
let noiseBuf = null;
let isPlaying = false;
let beatTimer = null;
let beatStep = 0;
let beatNextTime = 0;

let revGain = null, delGain = null, delNode = null, outGain = null, beatBus = null;
let eqPresence = null, convolver = null, doubleGain = null, radioLp = null, radioHp = null;

const btnPlay = document.getElementById("btnPlayFx");
const btnMix = document.getElementById("btnPlayMix");
const btnBounce = document.getElementById("btnBounceMix");
const tuneMode = document.getElementById("tuneMode");
const tuneScale = document.getElementById("tuneScale");
const voiceFx = document.getElementById("voiceFx");
const tuneBadge = document.getElementById("tuneBadge");
const roomSel = document.getElementById("roomSelect");
const revSlider = document.getElementById("revSlider");
const revVal = document.getElementById("revVal");
const delaySub = document.getElementById("delaySub");
const delSlider = document.getElementById("delSlider");
const delVal = document.getElementById("delVal");
const chkEq = document.getElementById("chkEq");
const chkDouble = document.getElementById("chkDouble");
const chkRadio = document.getElementById("chkRadio");
const gainSlider = document.getElementById("gainSlider");
const gainVal = document.getElementById("gainVal");
const beatSlider = document.getElementById("beatSlider");
const beatVal = document.getElementById("beatVal");
const nudgeSlider = document.getElementById("nudgeSlider");
const nudgeVal = document.getElementById("nudgeVal");
const statusLine = document.getElementById("statusLine");
const canvas = document.getElementById("meter");
const c2d = canvas.getContext("2d");

function unlockAudioSync() {{
  if (!actx) {{
    const AC = window.AudioContext || window.webkitAudioContext;
    actx = new AC();
  }}
  if (actx.state === "suspended") actx.resume();
  try {{
    const silent = actx.createBuffer(1, 1, actx.sampleRate);
    const s = actx.createBufferSource(); s.buffer = silent; s.connect(actx.destination); s.start(0);
  }} catch (e) {{}}
  if (!noiseBuf) noiseBuf = makeNoiseBuf(actx);
}}

function makeNoiseBuf(ac) {{
  const len = Math.floor(ac.sampleRate * 0.4);
  const b = ac.createBuffer(1, len, ac.sampleRate);
  const d = b.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
  return b;
}}

function midiToFreq(m) {{ return 440 * Math.pow(2, (m - 69) / 12); }}

function makeImpulse(ac, seconds, decay) {{
  const rate = ac.sampleRate, length = Math.floor(rate * seconds);
  const impulse = ac.createBuffer(2, length, rate);
  for (let ch = 0; ch < 2; ch++) {{
    const data = impulse.getChannelData(ch);
    for (let i = 0; i < length; i++) data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / length, decay);
  }}
  return impulse;
}}

function roomParams(name) {{
  if (name === "booth") return [0.45, 3.2];
  if (name === "opera") return [2.6, 2.0];
  return [1.3, 2.5];
}}

function getVocalBufferForPlayback(ac) {{
  const strength = Number(tuneMode.value);
  const scaleChoice = tuneScale.value;
  const vfx = voiceFx.value;
  const needsShift = (vfx === "deep_drill" || vfx === "harmonizer");
  if (strength <= 0.01 && !needsShift) return decodedVocal;

  const key = strength + "|" + scaleChoice + "|" + CFG.rootMidi + "|" + vfx;
  if (tunedVocalBuf && tunedCacheKey === key) return tunedVocalBuf;

  const sr = decodedVocal.sampleRate;
  const rawCh = decodedVocal.getChannelData(0);
  const rootPc = ((CFG.rootMidi % 12) + 12) % 12;
  const isChrom = scaleChoice === "chromatic";
  const maxSec = CFG.isPro ? 0 : (CFG.freeAutoTuneSec || 15.0);
  let tunedSamples = strength > 0.01
    ? applyScaleLockAutoTune(rawCh, sr, rootPc, strength, isChrom, maxSec)
    : new Float32Array(rawCh);

  if (vfx === "deep_drill") {{
    tunedSamples = applyFixedPitchShift(tunedSamples, sr, -4, maxSec);
  }} else if (vfx === "harmonizer") {{
    const harm = applyFixedPitchShift(tunedSamples, sr, 3, maxSec);
    const blended = new Float32Array(tunedSamples.length);
    for (let i = 0; i < blended.length; i++) {{
      blended[i] = Math.max(-1, Math.min(1, 0.80 * tunedSamples[i] + 0.36 * harm[i]));
    }}
    tunedSamples = blended;
  }}

  const outBuf = ac.createBuffer(1, tunedSamples.length, decodedVocal.sampleRate);
  outBuf.getChannelData(0).set(tunedSamples);
  tunedVocalBuf = outBuf;
  tunedCacheKey = key;
  return outBuf;
}}

function trigBeatStep(ac, dest, nBuf, step, t, stepDur) {{
  const d = CFG.drum, m = CFG.melody, kit = CFG.kit;
  if (d.kick[step]) {{
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = "sine"; o.frequency.setValueAtTime(160, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.08);
    g.gain.setValueAtTime(0.95, t); g.gain.exponentialRampToValueAtTime(0.001, t + kit.kick_decay);
    o.connect(g); g.connect(dest); o.start(t); o.stop(t + kit.kick_decay + 0.02);
  }}
  if (d.snare[step]) {{
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = nBuf; f.type = "highpass"; f.frequency.value = 1600;
    g.gain.setValueAtTime(0.48, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.15);
    s.connect(f); f.connect(g); g.connect(dest); s.start(t); s.stop(t + 0.16);
  }}
  if (d.hat[step]) {{
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = nBuf; f.type = "highpass"; f.frequency.value = kit.hat_bright;
    g.gain.setValueAtTime(0.20, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.045);
    s.connect(f); f.connect(g); g.connect(dest); s.start(t); s.stop(t + 0.05);
  }}
  if (m.bass[step]) {{
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = "triangle"; o.frequency.setValueAtTime(midiToFreq(CFG.rootMidi - 12 + (m.bass_notes[step] || 0)), t);
    g.gain.setValueAtTime(0.48, t); g.gain.exponentialRampToValueAtTime(0.001, t + Math.max(0.25, stepDur * 2.2));
    o.connect(g); g.connect(dest); o.start(t); o.stop(t + Math.max(0.27, stepDur * 2.3));
  }}
  if (m.chord[step] && m.voice === "banjo") {{
    const f0 = midiToFreq(CFG.rootMidi + 12 + (m.chord_roots[step] || 0));
    const o1 = ac.createOscillator(), bp = ac.createBiquadFilter(), g = ac.createGain();
    o1.type = "sawtooth"; o1.frequency.setValueAtTime(f0, t);
    bp.type = "bandpass"; bp.frequency.setValueAtTime(2200, t); bp.frequency.exponentialRampToValueAtTime(950, t + 0.22); bp.Q.value = 1.6;
    g.gain.setValueAtTime(0.001, t); g.gain.linearRampToValueAtTime(0.3, t + 0.004); g.gain.exponentialRampToValueAtTime(0.001, t + 0.26);
    o1.connect(bp); bp.connect(g); g.connect(dest); o1.start(t); o1.stop(t + 0.28);
  }} else if (m.chord[step]) {{
    const root = CFG.rootMidi + 12 + (m.chord_roots[step] || 0);
    const f = ac.createBiquadFilter(), g = ac.createGain();
    f.type = "lowpass"; f.frequency.value = 1800;
    const dur = Math.max(0.45, stepDur * 4);
    g.gain.setValueAtTime(0.001, t); g.gain.linearRampToValueAtTime(0.14, t + 0.08); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    f.connect(g); g.connect(dest);
    [0, 3, 7].forEach(iv => {{
      const o = ac.createOscillator(); o.type = "sawtooth"; o.frequency.setValueAtTime(midiToFreq(root + iv), t);
      o.connect(f); o.start(t); o.stop(t + dur + 0.03);
    }});
  }}
}}

async function decodeBase64Audio(ac, b64) {{
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return await new Promise((resolve, reject) => {{
    const p = ac.decodeAudioData(bytes.buffer.slice(0), resolve, reject);
    if (p && typeof p.then === "function") p.then(resolve, reject);
  }});
}}

function buildVocalChain(ac, srcNode, destNode) {{
  const hp = ac.createBiquadFilter(); hp.type = "highpass"; hp.frequency.value = chkRadio.checked ? 360 : 85;
  const lp = ac.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = chkRadio.checked ? 2600 : 18500;
  const eq = ac.createBiquadFilter(); eq.type = "peaking"; eq.frequency.value = 3400; eq.Q.value = 1.1; eq.gain.value = chkEq.checked ? 4.5 : 0.0;

  const comp = ac.createDynamicsCompressor();
  comp.threshold.value = -16; comp.ratio.value = 4.5; comp.attack.value = 0.005; comp.release.value = 0.12;

  const vfx = voiceFx.value;
  const dry = ac.createGain(); dry.gain.value = (vfx === "vocoder") ? 0.55 : 0.92;

  if (vfx === "studio_air") {{
    const air = ac.createBiquadFilter(); air.type = "highshelf"; air.frequency.value = 9500; air.gain.value = 4.0;
    const warm = ac.createBiquadFilter(); warm.type = "peaking"; warm.frequency.value = 180; warm.Q.value = 0.9; warm.gain.value = 2.5;
    eq.connect(warm); warm.connect(air); air.connect(comp);
  }}

  const dL = ac.createDelay(0.1); dL.delayTime.value = 0.011;
  const dR = ac.createDelay(0.1); dR.delayTime.value = 0.023;
  const merger = ac.createChannelMerger(2);
  const dblGain = ac.createGain(); dblGain.gain.value = chkDouble.checked ? 0.36 : 0.0;

  const conv = ac.createConvolver();
  const [sec, dec] = roomParams(roomSel.value);
  conv.buffer = makeImpulse(ac, sec, dec);
  const rGain = ac.createGain(); rGain.gain.value = Number(revSlider.value) / 100;

  const del = ac.createDelay(1.6);
  del.delayTime.value = Math.min(1.4, (60.0 / CFG.bpm) * Number(delaySub.value));
  const delFb = ac.createGain(); delFb.gain.value = 0.28;
  const delFilt = ac.createBiquadFilter(); delFilt.type = "lowpass"; delFilt.frequency.value = 2600;
  const dlGain = ac.createGain(); dlGain.gain.value = Number(delSlider.value) / 100;

  const vOut = ac.createGain(); vOut.gain.value = Number(gainSlider.value) / 100;

  srcNode.connect(hp); hp.connect(lp); lp.connect(eq);
  if (vfx !== "studio_air") eq.connect(comp);
  comp.connect(dry); dry.connect(vOut);
  if (vfx === "vocoder") {{
    const ring = ac.createGain(); ring.gain.value = 0;
    const carrier = ac.createOscillator(); carrier.type = "sine";
    carrier.frequency.value = midiToFreq(CFG.rootMidi + 12);
    carrier.connect(ring.gain);
    const ringWet = ac.createGain(); ringWet.gain.value = 0.45;
    comp.connect(ring); ring.connect(ringWet); ringWet.connect(vOut);
    carrier.start(ac.currentTime);
    carrier.stop(ac.currentTime + 400);
  }}
  comp.connect(dL); dL.connect(merger, 0, 0);
  comp.connect(dR); dR.connect(merger, 0, 1);
  merger.connect(dblGain); dblGain.connect(vOut);
  comp.connect(conv); conv.connect(rGain); rGain.connect(vOut);
  comp.connect(del); del.connect(delFilt); delFilt.connect(delFb); delFb.connect(del);
  delFilt.connect(dlGain); dlGain.connect(vOut);
  vOut.connect(destNode);
  return {{ hp, lp, eq, conv, rGain, del, dlGain, dblGain, vOut }};
}}

function updateParams() {{
  revVal.textContent = revSlider.value + "%";
  delVal.textContent = delSlider.value + "%";
  gainVal.textContent = gainSlider.value + "%";
  beatVal.textContent = beatSlider.value + "%";
  const nudge = Number(nudgeSlider.value);
  nudgeVal.textContent = (nudge > 0 ? "+" : "") + nudge + " ms";
  const tVal = Number(tuneMode.value);
  tuneBadge.textContent = tVal <= 0 ? "OFF" : (Math.round(tVal * 100) + "%");
  if (!actx) return;
  const t = actx.currentTime;
  if (revGain) revGain.gain.setTargetAtTime(Number(revSlider.value) / 100, t, 0.02);
  if (delGain) delGain.gain.setTargetAtTime(Number(delSlider.value) / 100, t, 0.02);
  if (delNode) delNode.delayTime.setTargetAtTime(Math.min(1.4, (60.0 / CFG.bpm) * Number(delaySub.value)), t, 0.02);
  if (outGain) outGain.gain.setTargetAtTime(Number(gainSlider.value) / 100, t, 0.02);
  if (beatBus) beatBus.gain.setTargetAtTime((Number(beatSlider.value) / 100) * 0.72, t, 0.02);
  if (eqPresence) eqPresence.gain.setTargetAtTime(chkEq.checked ? 4.5 : 0.0, t, 0.02);
  if (doubleGain) doubleGain.gain.setTargetAtTime(chkDouble.checked ? 0.36 : 0.0, t, 0.02);
  if (radioHp) radioHp.frequency.setTargetAtTime(chkRadio.checked ? 360 : 85, t, 0.02);
  if (radioLp) radioLp.frequency.setTargetAtTime(chkRadio.checked ? 2600 : 18500, t, 0.02);
}}

function stopTake() {{
  if (beatTimer) {{ clearInterval(beatTimer); beatTimer = null; }}
  if (activeVocalSrc) {{ try {{ activeVocalSrc.stop(); }} catch (e) {{}} activeVocalSrc = null; }}
  if (activeBeatSrc) {{ try {{ activeBeatSrc.stop(); }} catch (e) {{}} activeBeatSrc = null; }}
  isPlaying = false;
  btnPlay.textContent = "Vocal Solo FX"; btnPlay.classList.remove("playing");
  btnMix.textContent = "Play Beat + Vocal"; btnMix.classList.remove("playing");
}}

async function playTake(withBeat) {{
  unlockAudioSync();
  if (isPlaying) {{ stopTake(); return; }}
  statusLine.textContent = Number(tuneMode.value) > 0 ? "Locking vocals to " + CFG.keyName + " scale..." : "Loading studio audio...";
  if (!decodedVocal) decodedVocal = await decodeBase64Audio(actx, CFG.wavB64);
  if (withBeat && CFG.customBeatB64 && !decodedCustomBeat) {{
    decodedCustomBeat = await decodeBase64Audio(actx, CFG.customBeatB64);
  }}

  const vocalBuf = getVocalBufferForPlayback(actx);

  const master = actx.createGain();
  const limiter = actx.createDynamicsCompressor(); limiter.threshold.value = -3; limiter.ratio.value = 10;
  analyser = actx.createAnalyser(); analyser.fftSize = 256;
  master.connect(limiter); limiter.connect(analyser); analyser.connect(actx.destination);

  const vSrc = actx.createBufferSource();
  vSrc.buffer = vocalBuf;
  const nodes = buildVocalChain(actx, vSrc, master);
  radioHp = nodes.hp; radioLp = nodes.lp; eqPresence = nodes.eq;
  convolver = nodes.conv; revGain = nodes.rGain; delNode = nodes.del;
  delGain = nodes.dlGain; doubleGain = nodes.dblGain; outGain = nodes.vOut;

  beatBus = actx.createGain();
  beatBus.gain.value = (Number(beatSlider.value) / 100) * 0.72;
  beatBus.connect(master);

  const nudgeSec = Number(nudgeSlider.value) / 1000.0;
  const baseStart = actx.currentTime + 0.05;
  const vocalStart = baseStart + Math.max(0, nudgeSec);
  const vocalOffset = Math.max(0, -nudgeSec);

  vSrc.onended = () => {{ if (activeVocalSrc === vSrc) stopTake(); }};
  activeVocalSrc = vSrc;
  isPlaying = true;

  if (withBeat) {{
    btnMix.textContent = "Stop Mix"; btnMix.classList.add("playing");
    if (decodedCustomBeat) {{
      const bSrc = actx.createBufferSource(); bSrc.buffer = decodedCustomBeat; bSrc.loop = true;
      bSrc.connect(beatBus); bSrc.start(baseStart); activeBeatSrc = bSrc;
    }} else {{
      beatStep = 0; beatNextTime = baseStart;
      const stepDur = 60.0 / CFG.bpm / 4.0;
      beatTimer = setInterval(() => {{
        if (!isPlaying) return;
        while (beatNextTime < actx.currentTime + 0.12) {{
          trigBeatStep(actx, beatBus, noiseBuf, beatStep, beatNextTime, stepDur);
          beatNextTime += stepDur; beatStep = (beatStep + 1) % 16;
        }}
      }}, 25);
    }}
  }} else {{
    btnPlay.textContent = "Stop Solo"; btnPlay.classList.add("playing");
  }}

  if (Number(tuneMode.value) > 0) {{
    statusLine.textContent = CFG.isPro
      ? ("Auto-Tune active (" + tuneBadge.textContent + " · " + CFG.keyName + ")")
      : ("15s Free Auto-Tune Preview (" + tuneBadge.textContent + " · " + CFG.keyName + ") — Unlock Rocket Pro for full track");
  }} else {{
    statusLine.textContent = "";
  }}
  vSrc.start(vocalStart, Math.min(vocalOffset, Math.max(0, vocalBuf.duration - 0.05)));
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

async function bounceMasterMixWav() {{
  if (!CFG.isPro) {{
    statusLine.textContent = "Master Mix (.WAV) export is part of Rocket Pro (A$5.99/mo).";
    return;
  }}
  unlockAudioSync();
  const oldTxt = btnBounce.textContent;
  btnBounce.textContent = "Mastering .WAV..."; btnBounce.disabled = true;
  statusLine.textContent = "Rendering stereo 44.1 kHz master mix (Beat + Auto-Tune + FX Vocal)...";
  try {{
    if (!decodedVocal) decodedVocal = await decodeBase64Audio(actx, CFG.wavB64);
    if (CFG.customBeatB64 && !decodedCustomBeat) {{
      decodedCustomBeat = await decodeBase64Audio(actx, CFG.customBeatB64);
    }}
    const vocalBuf = getVocalBufferForPlayback(actx);
    const sr = 44100;
    const nudgeSec = Number(nudgeSlider.value) / 1000.0;
    const totalSec = Math.min(180, vocalBuf.duration + Math.max(0, nudgeSec) + 2.2);
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const off = new OAC(2, Math.ceil(totalSec * sr), sr);

    const master = off.createGain();
    const limiter = off.createDynamicsCompressor(); limiter.threshold.value = -2.5; limiter.ratio.value = 12;
    master.connect(limiter); limiter.connect(off.destination);

    const vSrc = off.createBufferSource();
    vSrc.buffer = vocalBuf;
    buildVocalChain(off, vSrc, master);
    const vStart = 0.04 + Math.max(0, nudgeSec);
    const vOffset = Math.max(0, -nudgeSec);
    vSrc.start(vStart, Math.min(vOffset, Math.max(0, vocalBuf.duration - 0.05)));

    const bGain = off.createGain();
    bGain.gain.value = (Number(beatSlider.value) / 100) * 0.72;
    bGain.connect(master);

    if (decodedCustomBeat) {{
      const bSrc = off.createBufferSource(); bSrc.buffer = decodedCustomBeat; bSrc.loop = true;
      bSrc.connect(bGain); bSrc.start(0.04); bSrc.stop(totalSec - 0.05);
    }} else {{
      const nBuf = makeNoiseBuf(off);
      const stepDur = 60.0 / CFG.bpm / 4.0;
      const totalSteps = Math.ceil((totalSec - 0.4) / stepDur);
      for (let i = 0; i < totalSteps; i++) trigBeatStep(off, bGain, nBuf, i % 16, 0.04 + i * stepDur, stepDur);
    }}

    const rendered = await off.startRendering();
    // Verify non-silent buffer & gently normalize quiet iPhone mic takes before WAV encoding
    let peak = 0;
    for (let c = 0; c < rendered.numberOfChannels; c++) {{
      const ch = rendered.getChannelData(c);
      for (let i = 0; i < ch.length; i++) {{
        const a = Math.abs(ch[i]);
        if (a > peak) peak = a;
      }}
    }}
    if (peak < 0.0005) {{
      statusLine.textContent = "Rendered mix was silent — check your vocal recording or Beat Bed level.";
      return;
    }}
    if (peak < 0.55) {{
      const boost = Math.min(2.8, 0.85 / peak);
      for (let c = 0; c < rendered.numberOfChannels; c++) {{
        const ch = rendered.getChannelData(c);
        for (let i = 0; i < ch.length; i++) ch[i] = Math.max(-0.98, Math.min(0.98, ch[i] * boost));
      }}
    }}

    const blob = encodeWavStereo(rendered);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = "jets_sound_rocket_master_mix.wav";
    document.body.appendChild(a); a.click();
    setTimeout(() => {{ URL.revokeObjectURL(url); a.remove(); }}, 1800);
    statusLine.textContent = "Master mix downloaded (" + rendered.duration.toFixed(1) + "s stereo 44.1 kHz .WAV)!";
  }} catch (err) {{
    statusLine.textContent = "Bounce hit a snag: " + String(err);
  }} finally {{
    btnBounce.textContent = oldTxt; btnBounce.disabled = false;
  }}
}}

function drawMeter() {{
  requestAnimationFrame(drawMeter);
  const w = canvas.width, h = canvas.height;
  c2d.fillStyle = "#07090e"; c2d.fillRect(0, 0, w, h);
  if (!analyser || !isPlaying) {{
    c2d.strokeStyle = "#1e293b"; c2d.lineWidth = 2;
    c2d.beginPath(); c2d.moveTo(0, h / 2); c2d.lineTo(w, h / 2); c2d.stroke();
    return;
  }}
  const data = new Uint8Array(analyser.fftSize);
  analyser.getByteTimeDomainData(data);
  c2d.strokeStyle = Number(tuneMode.value) > 0 ? "#a78bfa" : "#f97316";
  c2d.lineWidth = 2.2;
  c2d.beginPath();
  const slice = w / data.length;
  for (let i = 0; i < data.length; i++) {{
    const y = (data[i] / 128.0) * (h / 2);
    if (i === 0) c2d.moveTo(0, y); else c2d.lineTo(i * slice, y);
  }}
  c2d.stroke();
}}

btnPlay.addEventListener("click", () => playTake(false));
btnMix.addEventListener("click", () => playTake(true));
btnBounce.addEventListener("click", bounceMasterMixWav);
tuneMode.addEventListener("change", () => {{ tunedCacheKey = ""; updateParams(); }});
voiceFx.addEventListener("change", () => {{ tunedCacheKey = ""; updateParams(); }});
tuneScale.addEventListener("change", () => {{ tunedCacheKey = ""; updateParams(); }});
revSlider.addEventListener("input", updateParams);
delSlider.addEventListener("input", updateParams);
delaySub.addEventListener("change", updateParams);
chkEq.addEventListener("change", updateParams);
chkDouble.addEventListener("change", updateParams);
chkRadio.addEventListener("change", updateParams);
gainSlider.addEventListener("input", updateParams);
beatSlider.addEventListener("input", updateParams);
nudgeSlider.addEventListener("input", updateParams);
roomSel.addEventListener("change", () => {{
  if (actx && convolver) {{
    const [sec, dec] = roomParams(roomSel.value);
    convolver.buffer = makeImpulse(actx, sec, dec);
  }}
}});

drawMeter();
</script>
</body>
</html>"""
