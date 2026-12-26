"""4-Track Live Loop Station (Boss RC-505 style): Bar-Sync Auto-Trim, Live Track Mutes & Master Loop .WAV Bounce."""

from __future__ import annotations

import base64
import io
import json
import struct
import wave
from typing import Any

LOOP_TRACK_NAMES: tuple[str, ...] = (
    "Track 1 · Beatbox / Perc",
    "Track 2 · Bass / Rhythm",
    "Track 3 · Main Hook / Lead",
    "Track 4 · Ad-Libs / Harmony",
)

LOOP_BAR_OPTIONS: tuple[int, ...] = (1, 2, 4)


def _safe_json_for_script(payload: Any) -> str:
    return json.dumps(payload).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def trim_and_quantize_wav_loop(
    raw_bytes: bytes,
    *,
    bpm: int = 120,
    bars: int = 2,
    silence_thresh: float = 0.015,
) -> bytes:
    """Trim leading dead air and snap a 16-bit PCM WAV cleanly to exact musical bar length.

    Non-WAV inputs (e.g. .m4a/.mp4/.webm) are returned untouched for browser Web Audio decoding.
    """
    if not raw_bytes or len(raw_bytes) < 64 or not (raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WAVE"):
        return raw_bytes

    try:
        with wave.open(io.BytesIO(raw_bytes), "rb") as wf:
            nch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate() or 44100
            nframes = wf.getnframes()
            pcm = wf.readframes(nframes)
    except Exception:
        return raw_bytes

    if sw != 2 or nframes <= 0:
        return raw_bytes

    total_samples = len(pcm) // 2
    samples = list(struct.unpack(f"<{total_samples}h", pcm[: total_samples * 2]))
    frame_count = total_samples // max(1, nch)

    # Locate first audible frame above threshold (leave 15ms pre-roll so attacks stay crisp)
    thresh_int = int(silence_thresh * 32767)
    first_frame = 0
    for fi in range(frame_count):
        base = fi * nch
        if any(abs(samples[base + c]) >= thresh_int for c in range(nch)):
            first_frame = max(0, fi - int(sr * 0.015))
            break

    trimmed = samples[first_frame * nch :]

    # Exact target frame length for `bars` bars of 4/4 at `bpm`
    safe_bpm = max(65, min(165, int(bpm)))
    safe_bars = max(1, min(8, int(bars)))
    bar_sec = (60.0 / safe_bpm) * 4.0
    target_frames = max(int(sr * 0.5), int(round(bar_sec * safe_bars * sr)))
    target_samples = target_frames * nch

    if len(trimmed) >= target_samples:
        quantized = trimmed[:target_samples]
    else:
        quantized = trimmed + [0] * (target_samples - len(trimmed))

    # Apply a smooth 8ms fade-in and 12ms fade-out so loop seams never click!
    fade_in = min(int(sr * 0.008), target_frames // 8)
    fade_out = min(int(sr * 0.012), target_frames // 8)
    for fi in range(fade_in):
        gain = fi / float(max(1, fade_in))
        for c in range(nch):
            quantized[fi * nch + c] = int(quantized[fi * nch + c] * gain)
    for fi in range(fade_out):
        idx = target_frames - 1 - fi
        gain = fi / float(max(1, fade_out))
        for c in range(nch):
            quantized[idx * nch + c] = int(quantized[idx * nch + c] * gain)

    out_io = io.BytesIO()
    with wave.open(out_io, "wb") as out_wf:
        out_wf.setnchannels(nch)
        out_wf.setsampwidth(2)
        out_wf.setframerate(sr)
        out_wf.writeframes(struct.pack(f"<{len(quantized)}h", *quantized))
    return out_io.getvalue()


def looper_deck_html(
    *,
    tracks: list[dict[str, Any]],
    bpm: int = 120,
    bars: int = 2,
    is_pro: bool = True,
) -> str:
    """Return a zero-CDN 4-Track Interactive Loop Station (live mute pads, faders, click, Master WAV bounce)."""
    payload_tracks: list[dict[str, Any]] = []
    for idx in range(4):
        tr = tracks[idx] if idx < len(tracks) and tracks[idx] else {}
        raw = tr.get("audio_bytes") or b""
        payload_tracks.append(
            {
                "idx": idx,
                "name": str(tr.get("name") or LOOP_TRACK_NAMES[idx]),
                "label": str(tr.get("clip_label") or ""),
                "audioB64": base64.b64encode(raw).decode("ascii") if raw else "",
                "hasAudio": bool(raw),
            }
        )

    cfg = {
        "tracks": payload_tracks,
        "bpm": max(65, min(165, int(bpm))),
        "bars": max(1, min(8, int(bars))),
        "isPro": bool(is_pro),
    }
    cfg_json = _safe_json_for_script(cfg)

    bounce_label = "Bounce 4-Track Loop Mix (.WAV)" if is_pro else "🔒 Loop Mix .WAV (Rocket Pro)"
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
    --cyan: #06b6d4;
    --pink: #ec4899;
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
  .station {{
    background: linear-gradient(180deg, #161c29 0%, #0f141e 100%);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .top {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }}
  .title {{ font-size: 15px; font-weight: 800; }}
  .sub {{ font-size: 12px; color: var(--muted); }}
  .transport {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .btn {{
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--text);
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }}
  .btn-play {{ background: linear-gradient(135deg, var(--accent), #6d28d9); border-color: #8b5cf6; min-width: 126px; }}
  .btn-play.playing {{ background: linear-gradient(135deg, #dc2626, #b91c1c); border-color: #ef4444; }}
  .btn-bounce {{ background: linear-gradient(135deg, #059669, #047857); border-color: #34d399; }}
  .btn-bounce:disabled {{ opacity: 0.55; cursor: not-allowed; background: #1f2937; border-color: #374151; }}
  .pill {{
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--panel2); border: 1px solid var(--border);
    border-radius: 999px; padding: 7px 11px; font-size: 12px; font-weight: 600; cursor: pointer;
  }}
  .pill input {{ accent-color: var(--orange); }}
  .progress-wrap {{
    height: 10px;
    background: #07090e;
    border: 1px solid var(--border);
    border-radius: 999px;
    overflow: hidden;
  }}
  .progress-bar {{
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, var(--accent), var(--orange), #fde047);
    transition: width 0.05s linear;
  }}
  .tracks {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
    gap: 10px;
  }}
  .track-card {{
    background: rgba(11, 14, 20, 0.72);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }}
  .track-card.loaded {{ border-color: #3b4b66; }}
  .pad-btn {{
    width: 100%;
    min-height: 74px;
    border-radius: 12px;
    border: 2px solid #334155;
    background: #131926;
    color: var(--text);
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 4px;
    padding: 8px;
    touch-action: manipulation;
    transition: transform 0.08s ease, box-shadow 0.15s ease;
  }}
  .pad-btn:active {{ transform: scale(0.97); }}
  .pad-btn.empty {{ opacity: 0.5; cursor: default; }}
  .pad-btn.live.c0 {{ background: rgba(249, 115, 22, 0.24); border-color: #f97316; box-shadow: 0 0 14px rgba(249, 115, 22, 0.3); }}
  .pad-btn.live.c1 {{ background: rgba(124, 58, 237, 0.28); border-color: #8b5cf6; box-shadow: 0 0 14px rgba(124, 58, 237, 0.3); }}
  .pad-btn.live.c2 {{ background: rgba(6, 182, 212, 0.22); border-color: #06b6d4; box-shadow: 0 0 14px rgba(6, 182, 212, 0.3); }}
  .pad-btn.live.c3 {{ background: rgba(236, 72, 153, 0.22); border-color: #ec4899; box-shadow: 0 0 14px rgba(236, 72, 153, 0.3); }}
  .pad-btn.muted {{ background: #1e1b24; border-color: #7f1d1d; color: #fca5a5; }}
  .pad-sub {{ font-size: 11px; color: var(--muted); font-weight: 600; }}
  .slider-meta {{ display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); }}
  .slider-meta strong {{ color: var(--text); }}
  input[type="range"] {{ width: 100%; }}
  .status-line {{ font-size: 11px; color: #93c5fd; min-height: 16px; }}
</style>
</head>
<body>
<div class="station">
  <div class="top">
    <div>
      <div class="title">🔁 4-Track Live Loop Station · {bars} Bar Loop @ {bpm} BPM</div>
      <div class="sub">Tap glowing track pads LIVE to drop layers in &amp; out (Boss RC-505 style)</div>
    </div>
    <div class="transport">
      <button id="btnPlayAll" class="btn btn-play" type="button">Play Loop Station</button>
      <label class="pill" title="Audible metronome click on beats 1-2-3-4 to keep your layers tight">
        <input id="chkClick" type="checkbox" />
        <span>Metronome Click</span>
      </label>
      <button id="btnBounceLoop" class="btn btn-bounce" type="button" {bounce_disabled}>{bounce_label}</button>
    </div>
  </div>

  <div class="progress-wrap"><div id="progBar" class="progress-bar"></div></div>
  <div id="tracksGrid" class="tracks"></div>
  <div id="statusLine" class="status-line"></div>
</div>

<script>
const CFG = {cfg_json};
const LOOP_DUR_SEC = (60.0 / CFG.bpm) * 4.0 * CFG.bars;

let actx = null;
let isPlaying = false;
let loopStartTime = 0;
let rafId = null;
let clickTimer = null;
let nextClickTime = 0;
let clickBeat = 0;

const decoded = [null, null, null, null];
const activeSources = [null, null, null, null];
const trackGains = [null, null, null, null];
const muted = [false, false, false, false];
const volumes = [0.95, 0.90, 0.95, 0.85];

const gridEl = document.getElementById("tracksGrid");
const btnPlayAll = document.getElementById("btnPlayAll");
const btnBounceLoop = document.getElementById("btnBounceLoop");
const chkClick = document.getElementById("chkClick");
const progBar = document.getElementById("progBar");
const statusLine = document.getElementById("statusLine");

function unlockAudio() {{
  if (!actx) {{
    const AC = window.AudioContext || window.webkitAudioContext;
    actx = new AC();
  }}
  if (actx.state === "suspended") actx.resume();
  try {{
    const s = actx.createBufferSource();
    s.buffer = actx.createBuffer(1, 1, actx.sampleRate);
    s.connect(actx.destination);
    s.start(0);
  }} catch (e) {{}}
}}

async function decodeTrack(idx) {{
  const tr = CFG.tracks[idx];
  if (!tr || !tr.hasAudio) return null;
  if (decoded[idx]) return decoded[idx];
  const bin = atob(tr.audioB64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  decoded[idx] = await new Promise((resolve, reject) => {{
    const p = actx.decodeAudioData(bytes.buffer.slice(0), resolve, reject);
    if (p && typeof p.then === "function") p.then(resolve, reject);
  }});
  return decoded[idx];
}}

function buildTrackCards() {{
  gridEl.innerHTML = "";
  CFG.tracks.forEach((tr, idx) => {{
    const card = document.createElement("div");
    card.className = "track-card" + (tr.hasAudio ? " loaded" : "");

    const pad = document.createElement("button");
    pad.type = "button";
    pad.id = "pad_" + idx;
    pad.className = "pad-btn c" + idx + (tr.hasAudio ? " live" : " empty");

    const titleEl = document.createElement("div");
    titleEl.textContent = tr.name;
    const subEl = document.createElement("div");
    subEl.className = "pad-sub";
    subEl.id = "sub_" + idx;
    subEl.textContent = tr.hasAudio ? ("LIVE · " + (tr.label || "Loaded Loop")) : "Empty — record above";

    pad.appendChild(titleEl);
    pad.appendChild(subEl);
    pad.addEventListener("click", () => {{
      if (!tr.hasAudio) return;
      muted[idx] = !muted[idx];
      pad.classList.toggle("muted", muted[idx]);
      pad.classList.toggle("live", !muted[idx]);
      subEl.textContent = muted[idx] ? "MUTED (Tap to Drop In)" : ("LIVE · " + (tr.label || "Loaded Loop"));
      if (trackGains[idx] && actx) {{
        trackGains[idx].gain.setTargetAtTime(muted[idx] ? 0.0 : volumes[idx], actx.currentTime, 0.015);
      }}
    }});

    const meta = document.createElement("div");
    meta.className = "slider-meta";
    const lbl = document.createElement("span"); lbl.textContent = "Track Level";
    const val = document.createElement("strong"); val.textContent = Math.round(volumes[idx] * 100) + "%";
    meta.appendChild(lbl); meta.appendChild(val);

    const slider = document.createElement("input");
    slider.type = "range"; slider.min = "0"; slider.max = "130"; slider.value = String(Math.round(volumes[idx] * 100));
    slider.disabled = !tr.hasAudio;
    slider.addEventListener("input", e => {{
      volumes[idx] = Number(e.target.value) / 100;
      val.textContent = e.target.value + "%";
      if (trackGains[idx] && actx && !muted[idx]) {{
        trackGains[idx].gain.setTargetAtTime(volumes[idx], actx.currentTime, 0.02);
      }}
    }});

    card.appendChild(pad);
    card.appendChild(meta);
    card.appendChild(slider);
    gridEl.appendChild(card);
  }});
}}

function playClick(t, accent) {{
  const osc = actx.createOscillator(), g = actx.createGain();
  osc.type = "triangle";
  osc.frequency.setValueAtTime(accent ? 1320 : 880, t);
  g.gain.setValueAtTime(0.22, t);
  g.gain.exponentialRampToValueAtTime(0.001, t + 0.055);
  osc.connect(g); g.connect(actx.destination);
  osc.start(t); osc.stop(t + 0.06);
}}

function stopAll() {{
  isPlaying = false;
  if (clickTimer) {{ clearInterval(clickTimer); clickTimer = null; }}
  if (rafId) {{ cancelAnimationFrame(rafId); rafId = null; }}
  for (let i = 0; i < 4; i++) {{
    if (activeSources[i]) {{ try {{ activeSources[i].stop(); }} catch (e) {{}} activeSources[i] = null; }}
  }}
  btnPlayAll.textContent = "Play Loop Station";
  btnPlayAll.classList.remove("playing");
  progBar.style.width = "0%";
}}

function updateProgress() {{
  if (!isPlaying || !actx) return;
  const elapsed = (actx.currentTime - loopStartTime) % LOOP_DUR_SEC;
  const pct = Math.max(0, Math.min(100, (elapsed / LOOP_DUR_SEC) * 100));
  progBar.style.width = pct.toFixed(1) + "%";
  rafId = requestAnimationFrame(updateProgress);
}}

async function startAll() {{
  unlockAudio();
  if (isPlaying) {{ stopAll(); return; }}
  const anyLoaded = CFG.tracks.some(t => t.hasAudio);
  if (!anyLoaded && !chkClick.checked) {{
    statusLine.textContent = "Record or assign at least 1 track above (or turn on Metronome Click) to start looping.";
    return;
  }}
  statusLine.textContent = "Syncing loop layers...";
  for (let i = 0; i < 4; i++) {{
    if (CFG.tracks[i].hasAudio) await decodeTrack(i);
  }}

  const master = actx.createDynamicsCompressor();
  master.threshold.value = -6; master.ratio.value = 6;
  master.connect(actx.destination);

  const startAt = actx.currentTime + 0.05;
  loopStartTime = startAt;

  for (let i = 0; i < 4; i++) {{
    if (!decoded[i]) continue;
    const src = actx.createBufferSource();
    src.buffer = decoded[i];
    src.loop = true;
    src.loopStart = 0;
    src.loopEnd = Math.min(decoded[i].duration, LOOP_DUR_SEC);
    const g = actx.createGain();
    g.gain.value = muted[i] ? 0.0 : volumes[i];
    src.connect(g); g.connect(master);
    src.start(startAt);
    activeSources[i] = src;
    trackGains[i] = g;
  }}

  const beatSec = 60.0 / CFG.bpm;
  nextClickTime = startAt;
  clickBeat = 0;
  clickTimer = setInterval(() => {{
    if (!isPlaying) return;
    while (nextClickTime < actx.currentTime + 0.12) {{
      if (chkClick.checked) playClick(nextClickTime, clickBeat % 4 === 0);
      nextClickTime += beatSec;
      clickBeat++;
    }}
  }}, 25);

  isPlaying = true;
  btnPlayAll.textContent = "Stop Loop Station";
  btnPlayAll.classList.add("playing");
  statusLine.textContent = "Looping live (" + CFG.bars + " bars @ " + CFG.bpm + " BPM) — tap any track pad to mute/unmute!";
  updateProgress();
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

async function bounceLoopMixWav() {{
  if (!CFG.isPro) return;
  unlockAudio();
  const activeIdxs = [0, 1, 2, 3].filter(i => CFG.tracks[i].hasAudio && !muted[i]);
  if (!activeIdxs.length) {{
    statusLine.textContent = "Record and unmute at least 1 track before bouncing your Loop Mix.";
    return;
  }}
  const oldTxt = btnBounceLoop.textContent;
  btnBounceLoop.textContent = "Bouncing 4x Loop..."; btnBounceLoop.disabled = true;
  try {{
    for (const i of activeIdxs) await decodeTrack(i);
    const sr = 44100;
    const totalSec = LOOP_DUR_SEC * 4 + 0.15;
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const off = new OAC(2, Math.ceil(totalSec * sr), sr);
    const comp = off.createDynamicsCompressor();
    comp.threshold.value = -4; comp.ratio.value = 8;
    comp.connect(off.destination);

    for (const i of activeIdxs) {{
      const src = off.createBufferSource();
      src.buffer = decoded[i];
      src.loop = true;
      src.loopStart = 0;
      src.loopEnd = Math.min(decoded[i].duration, LOOP_DUR_SEC);
      const g = off.createGain();
      g.gain.value = volumes[i];
      src.connect(g); g.connect(comp);
      src.start(0.02);
      src.stop(LOOP_DUR_SEC * 4 + 0.02);
    }}
    const rendered = await off.startRendering();
    const blob = encodeWavStereo(rendered);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = "jets_sound_rocket_loop_mix_" + CFG.bpm + "bpm.wav";
    document.body.appendChild(a); a.click();
    setTimeout(() => {{ URL.revokeObjectURL(url); a.remove(); }}, 1500);
    statusLine.textContent = "4-Track Loop Mix downloaded (" + rendered.duration.toFixed(1) + "s stereo .WAV)!";
  }} catch (err) {{
    statusLine.textContent = "Loop bounce hit a snag: " + String(err);
  }} finally {{
    btnBounceLoop.textContent = oldTxt; btnBounceLoop.disabled = false;
  }}
}}

btnPlayAll.addEventListener("click", startAll);
btnBounceLoop.addEventListener("click", bounceLoopMixWav);
buildTrackCards();
</script>
</body>
</html>"""
