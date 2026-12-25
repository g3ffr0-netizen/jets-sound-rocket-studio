"""Web Audio Studio Vocal FX Playback & Beat-Mix Chain (iOS Safari & zero-CDN ready)."""

from __future__ import annotations

import base64
import json
from typing import Any

from studio.beat_engine import DRUM_PRESETS, KEY_ROOT_MIDI, MELODY_PRESETS


def _safe_json_for_script(payload: Any) -> str:
    return json.dumps(payload).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def encode_audio_b64(raw_bytes: bytes) -> str:
    """Base64-encode WAV audio bytes for safe browser Web Audio decoding."""
    return base64.b64encode(raw_bytes).decode("ascii")


def vocal_fx_player_html(
    *,
    wav_b64: str,
    take_label: str = "Take 1",
    bpm: int = 140,
    drum_dna: str = "Aussie / UK Drill",
    melody_dna: str = "Dark Operatic Strings",
    key_name: str = "C Minor",
) -> str:
    """Return a zero-CDN Web Audio Vocal FX + Backing Beat Mix Player (iPhone Safari safe)."""
    drum = DRUM_PRESETS.get(drum_dna, DRUM_PRESETS["Aussie / UK Drill"])
    melody = MELODY_PRESETS.get(melody_dna, MELODY_PRESETS["Dark Operatic Strings"])
    root_midi = KEY_ROOT_MIDI.get(key_name, 48)

    cfg = {
        "wavB64": wav_b64,
        "takeLabel": str(take_label or "Take 1"),
        "bpm": max(65, min(165, int(bpm))),
        "drum": drum,
        "melody": melody,
        "rootMidi": root_midi,
    }
    cfg_json = _safe_json_for_script(cfg)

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
    gap: 12px;
  }}
  .top {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }}
  .title {{
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 0.02em;
  }}
  .sub {{
    font-size: 12px;
    color: var(--muted);
  }}
  .btn-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }}
  .btn {{
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--text);
    border-radius: 9px;
    padding: 10px 15px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }}
  .btn-play {{
    background: linear-gradient(135deg, var(--accent), #6d28d9);
    border-color: #8b5cf6;
  }}
  .btn-play.playing {{
    background: linear-gradient(135deg, #dc2626, #b91c1c);
    border-color: #ef4444;
  }}
  .btn-mix {{
    background: linear-gradient(135deg, #c2410c, #ea580c);
    border-color: #fb923c;
  }}
  canvas#meter {{
    width: 100%;
    height: 60px;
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
</style>
</head>
<body>
<div class="rack">
  <div class="top">
    <div>
      <div id="takeTitle" class="title"></div>
      <div class="sub">Audition solo or lay your FX vocal straight over your active beat</div>
    </div>
    <div class="btn-row">
      <button id="btnPlayMix" class="btn btn-mix" type="button">Play Beat + Vocal</button>
      <button id="btnPlayFx" class="btn btn-play" type="button">Vocal Solo FX</button>
    </div>
  </div>

  <canvas id="meter" width="720" height="60"></canvas>

  <div class="fx-grid">
    <div class="knob-card">
      <div class="knob-head"><span>Studio Space</span><strong id="revVal">28%</strong></div>
      <select id="roomSelect">
        <option value="booth">Dry Booth (0.4s)</option>
        <option value="plate" selected>Studio Plate (1.3s)</option>
        <option value="opera">Opera Hall (2.6s)</option>
      </select>
      <input id="revSlider" type="range" min="0" max="85" value="28" />
    </div>

    <div class="knob-card">
      <div class="knob-head"><span>BPM Slap Delay</span><strong id="delVal">18%</strong></div>
      <select id="delaySub">
        <option value="0.5" selected>1/8 Note Sync</option>
        <option value="1.0">1/4 Note Echo</option>
        <option value="0.75">Dotted 1/8 Throw</option>
      </select>
      <input id="delSlider" type="range" min="0" max="60" value="18" />
    </div>

    <div class="knob-card">
      <div class="knob-head"><span>Vocal Level</span><strong id="gainVal">105%</strong></div>
      <label class="check-pill">
        <input id="chkEq" type="checkbox" checked />
        <span>Clarity EQ + Comp</span>
      </label>
      <input id="gainSlider" type="range" min="40" max="160" value="105" />
    </div>

    <div class="knob-card">
      <div class="knob-head"><span>Beat Bed Level</span><strong id="beatVal">60%</strong></div>
      <div class="sub">Mixes under your vocal during Beat + Vocal playback</div>
      <input id="beatSlider" type="range" min="0" max="100" value="60" />
    </div>
  </div>
</div>

<script>
const CFG = {cfg_json};
document.getElementById("takeTitle").textContent = "Studio FX Rack · " + CFG.takeLabel;

let actx = null;
let decodedBuf = null;
let activeSource = null;
let analyser = null;
let noiseBuf = null;
let isPlaying = false;
let beatTimer = null;
let beatStep = 0;
let beatNextTime = 0;

let dryGain = null, revGain = null, delGain = null, delNode = null, outGain = null, beatBus = null;
let eqPresence = null, compNode = null, convolver = null;

const btnPlay = document.getElementById("btnPlayFx");
const btnMix = document.getElementById("btnPlayMix");
const roomSel = document.getElementById("roomSelect");
const revSlider = document.getElementById("revSlider");
const revVal = document.getElementById("revVal");
const delaySub = document.getElementById("delaySub");
const delSlider = document.getElementById("delSlider");
const delVal = document.getElementById("delVal");
const chkEq = document.getElementById("chkEq");
const gainSlider = document.getElementById("gainSlider");
const gainVal = document.getElementById("gainVal");
const beatSlider = document.getElementById("beatSlider");
const beatVal = document.getElementById("beatVal");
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
    const s = actx.createBufferSource();
    s.buffer = silent;
    s.connect(actx.destination);
    s.start(0);
  }} catch (e) {{}}
  if (!noiseBuf) {{
    const len = actx.sampleRate * 0.4;
    noiseBuf = actx.createBuffer(1, len, actx.sampleRate);
    const d = noiseBuf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
  }}
}}

function midiToFreq(m) {{ return 440 * Math.pow(2, (m - 69) / 12); }}

function makeImpulse(ctx, seconds, decay) {{
  const rate = ctx.sampleRate;
  const length = Math.floor(rate * seconds);
  const impulse = ctx.createBuffer(2, length, rate);
  for (let ch = 0; ch < 2; ch++) {{
    const data = impulse.getChannelData(ch);
    for (let i = 0; i < length; i++) {{
      data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / length, decay);
    }}
  }}
  return impulse;
}}

function roomParams(name) {{
  if (name === "booth") return [0.45, 3.2];
  if (name === "opera") return [2.6, 2.0];
  return [1.3, 2.5];
}}

function triggerBeatStep(step, t, stepDur) {{
  if (!beatBus) return;
  const d = CFG.drum, m = CFG.melody;
  if (d.kick[step]) {{
    const o = actx.createOscillator(), g = actx.createGain();
    o.type = "sine"; o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(44, t + 0.09);
    g.gain.setValueAtTime(0.9, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.30);
    o.connect(g); g.connect(beatBus); o.start(t); o.stop(t + 0.32);
  }}
  if (d.snare[step]) {{
    const s = actx.createBufferSource(), f = actx.createBiquadFilter(), g = actx.createGain();
    s.buffer = noiseBuf; f.type = "highpass"; f.frequency.value = 1400;
    g.gain.setValueAtTime(0.45, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.14);
    s.connect(f); f.connect(g); g.connect(beatBus); s.start(t); s.stop(t + 0.15);
  }}
  if (d.hat[step]) {{
    const s = actx.createBufferSource(), f = actx.createBiquadFilter(), g = actx.createGain();
    s.buffer = noiseBuf; f.type = "highpass"; f.frequency.value = 6800;
    g.gain.setValueAtTime(0.20, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.045);
    s.connect(f); f.connect(g); g.connect(beatBus); s.start(t); s.stop(t + 0.05);
  }}
  if (m.bass[step]) {{
    const o = actx.createOscillator(), g = actx.createGain();
    o.type = "triangle"; o.frequency.setValueAtTime(midiToFreq(CFG.rootMidi - 12 + (m.bass_notes[step] || 0)), t);
    g.gain.setValueAtTime(0.45, t); g.gain.exponentialRampToValueAtTime(0.001, t + Math.max(0.25, stepDur * 2.2));
    o.connect(g); g.connect(beatBus); o.start(t); o.stop(t + Math.max(0.27, stepDur * 2.3));
  }}
  if (m.chord[step]) {{
    const root = CFG.rootMidi + 12 + (m.chord_roots[step] || 0);
    const f = actx.createBiquadFilter(), g = actx.createGain();
    f.type = "lowpass"; f.frequency.value = 1600;
    const dur = Math.max(0.45, stepDur * 4);
    g.gain.setValueAtTime(0.001, t); g.gain.linearRampToValueAtTime(0.14, t + 0.08); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    f.connect(g); g.connect(beatBus);
    [0, 3, 7].forEach(iv => {{
      const o = actx.createOscillator(); o.type = "sawtooth"; o.frequency.setValueAtTime(midiToFreq(root + iv), t);
      o.connect(f); o.start(t); o.stop(t + dur + 0.03);
    }});
  }}
}}

function startBeatBed() {{
  beatStep = 0;
  beatNextTime = actx.currentTime + 0.02;
  const stepDur = 60.0 / CFG.bpm / 4.0;
  beatTimer = setInterval(() => {{
    if (!isPlaying) return;
    while (beatNextTime < actx.currentTime + 0.12) {{
      triggerBeatStep(beatStep, beatNextTime, stepDur);
      beatNextTime += stepDur;
      beatStep = (beatStep + 1) % 16;
    }}
  }}, 25);
}}

function updateParams() {{
  revVal.textContent = revSlider.value + "%";
  delVal.textContent = delSlider.value + "%";
  gainVal.textContent = gainSlider.value + "%";
  beatVal.textContent = beatSlider.value + "%";
  if (!actx) return;
  const revMix = Number(revSlider.value) / 100;
  const delMix = Number(delSlider.value) / 100;
  const gainScale = Number(gainSlider.value) / 100;
  const beatScale = (Number(beatSlider.value) / 100) * 0.7;
  const beatSec = 60.0 / CFG.bpm;
  const delSec = Math.min(1.4, beatSec * Number(delaySub.value));

  if (revGain) revGain.gain.setTargetAtTime(revMix, actx.currentTime, 0.02);
  if (delGain) delGain.gain.setTargetAtTime(delMix, actx.currentTime, 0.02);
  if (delNode) delNode.delayTime.setTargetAtTime(delSec, actx.currentTime, 0.02);
  if (outGain) outGain.gain.setTargetAtTime(gainScale, actx.currentTime, 0.02);
  if (beatBus) beatBus.gain.setTargetAtTime(beatScale, actx.currentTime, 0.02);
  if (eqPresence) eqPresence.gain.setTargetAtTime(chkEq.checked ? 4.5 : 0.0, actx.currentTime, 0.02);
}}

async function decodeTake() {{
  if (decodedBuf) return decodedBuf;
  const bin = atob(CFG.wavB64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  decodedBuf = await new Promise((resolve, reject) => {{
    const p = actx.decodeAudioData(bytes.buffer.slice(0), resolve, reject);
    if (p && typeof p.then === "function") p.then(resolve, reject);
  }});
  return decodedBuf;
}}

function stopTake() {{
  if (beatTimer) {{ clearInterval(beatTimer); beatTimer = null; }}
  if (activeSource) {{
    try {{ activeSource.stop(); }} catch (e) {{}}
    activeSource = null;
  }}
  isPlaying = false;
  btnPlay.textContent = "Vocal Solo FX";
  btnPlay.classList.remove("playing");
  btnMix.textContent = "Play Beat + Vocal";
  btnMix.classList.remove("playing");
}}

async function playTake(withBeat) {{
  unlockAudioSync();
  if (isPlaying) {{
    stopTake();
    return;
  }}
  await decodeTake();

  const src = actx.createBufferSource();
  src.buffer = decodedBuf;

  const hp = actx.createBiquadFilter();
  hp.type = "highpass";
  hp.frequency.value = 85;

  eqPresence = actx.createBiquadFilter();
  eqPresence.type = "peaking";
  eqPresence.frequency.value = 3400;
  eqPresence.Q.value = 1.1;
  eqPresence.gain.value = chkEq.checked ? 4.5 : 0.0;

  compNode = actx.createDynamicsCompressor();
  compNode.threshold.value = -16;
  compNode.ratio.value = 4.5;
  compNode.attack.value = 0.005;
  compNode.release.value = 0.12;

  dryGain = actx.createGain();
  dryGain.gain.value = 0.92;

  convolver = actx.createConvolver();
  const [sec, dec] = roomParams(roomSel.value);
  convolver.buffer = makeImpulse(actx, sec, dec);
  revGain = actx.createGain();
  revGain.gain.value = Number(revSlider.value) / 100;

  delNode = actx.createDelay(1.6);
  delNode.delayTime.value = Math.min(1.4, (60.0 / CFG.bpm) * Number(delaySub.value));
  const delFb = actx.createGain();
  delFb.gain.value = 0.28;
  const delFilter = actx.createBiquadFilter();
  delFilter.type = "lowpass";
  delFilter.frequency.value = 2600;
  delGain = actx.createGain();
  delGain.gain.value = Number(delSlider.value) / 100;

  outGain = actx.createGain();
  outGain.gain.value = Number(gainSlider.value) / 100;

  beatBus = actx.createGain();
  beatBus.gain.value = (Number(beatSlider.value) / 100) * 0.7;

  analyser = actx.createAnalyser();
  analyser.fftSize = 256;

  src.connect(hp);
  hp.connect(eqPresence);
  eqPresence.connect(compNode);

  compNode.connect(dryGain);
  dryGain.connect(outGain);

  compNode.connect(convolver);
  convolver.connect(revGain);
  revGain.connect(outGain);

  compNode.connect(delNode);
  delNode.connect(delFilter);
  delFilter.connect(delFb);
  delFb.connect(delNode);
  delFilter.connect(delGain);
  delGain.connect(outGain);

  outGain.connect(analyser);
  beatBus.connect(analyser);
  analyser.connect(actx.destination);

  src.onended = () => {{
    if (activeSource === src) stopTake();
  }};

  activeSource = src;
  isPlaying = true;
  if (withBeat) {{
    btnMix.textContent = "Stop Mix";
    btnMix.classList.add("playing");
    startBeatBed();
  }} else {{
    btnPlay.textContent = "Stop Solo";
    btnPlay.classList.add("playing");
  }}
  src.start(0);
}}

function drawMeter() {{
  requestAnimationFrame(drawMeter);
  const w = canvas.width, h = canvas.height;
  c2d.fillStyle = "#07090e";
  c2d.fillRect(0, 0, w, h);

  if (!analyser || !isPlaying) {{
    c2d.strokeStyle = "#1e293b";
    c2d.lineWidth = 2;
    c2d.beginPath();
    c2d.moveTo(0, h / 2);
    c2d.lineTo(w, h / 2);
    c2d.stroke();
    return;
  }}
  const data = new Uint8Array(analyser.fftSize);
  analyser.getByteTimeDomainData(data);
  c2d.strokeStyle = "#f97316";
  c2d.lineWidth = 2.2;
  c2d.beginPath();
  const slice = w / data.length;
  for (let i = 0; i < data.length; i++) {{
    const y = (data[i] / 128.0) * (h / 2);
    if (i === 0) c2d.moveTo(0, y);
    else c2d.lineTo(i * slice, y);
  }}
  c2d.stroke();
}}

btnPlay.addEventListener("click", () => playTake(false));
btnMix.addEventListener("click", () => playTake(true));
revSlider.addEventListener("input", updateParams);
delSlider.addEventListener("input", updateParams);
delaySub.addEventListener("change", updateParams);
chkEq.addEventListener("change", updateParams);
gainSlider.addEventListener("input", updateParams);
beatSlider.addEventListener("input", updateParams);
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
