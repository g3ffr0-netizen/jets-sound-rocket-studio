"""Web Audio Pro Vocal FX Rack, Custom Beat Import, Pocket Nudge, Stereo Doubler & 1-Click Master Mix WAV Bounce."""

from __future__ import annotations

import base64
import json
from typing import Any

from studio.beat_engine import DRUM_PRESETS, KEY_ROOT_MIDI, MELODY_PRESETS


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
    key_name: str = "C Minor",
    custom_beat_b64: str = "",
    custom_beat_name: str = "",
) -> str:
    """Return a zero-CDN Pro Vocal FX + Beat Mix Player with OfflineAudioContext Master WAV Export."""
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
        "customBeatB64": custom_beat_b64 or "",
        "customBeatName": str(custom_beat_name or ""),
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
  .btn-play {{
    background: linear-gradient(135deg, var(--accent), #6d28d9);
    border-color: #8b5cf6;
  }}
  .btn-mix {{
    background: linear-gradient(135deg, #c2410c, #ea580c);
    border-color: #fb923c;
  }}
  .btn-bounce {{
    background: linear-gradient(135deg, #059669, #047857);
    border-color: #34d399;
  }}
  .btn.playing {{
    background: linear-gradient(135deg, #dc2626, #b91c1c);
    border-color: #ef4444;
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
    grid-template-columns: repeat(auto-fit, minmax(155px, 1fr));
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
  .status-line {{
    font-size: 11px;
    color: #93c5fd;
    min-height: 16px;
  }}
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
      <button id="btnBounceMix" class="btn btn-bounce" type="button">Bounce Master Mix (.WAV)</button>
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

    <div class="knob-card">
      <div class="knob-head"><span>Beat Bed &amp; Pocket Sync</span><strong id="beatVal">62%</strong></div>
      <input id="beatSlider" type="range" min="0" max="100" value="62" />
      <div class="knob-head"><span>Vocal Nudge (AirPods)</span><strong id="nudgeVal">0 ms</strong></div>
      <input id="nudgeSlider" type="range" min="-250" max="250" step="10" value="0" />
    </div>
  </div>
  <div id="statusLine" class="status-line"></div>
</div>

<script>
const CFG = {cfg_json};
document.getElementById("takeTitle").textContent = "Pro Vocal FX Rack · " + CFG.takeLabel;
document.getElementById("beatSourceSub").textContent = CFG.customBeatB64
  ? ("Backing beat: Custom Upload (" + (CFG.customBeatName || "Uploaded Beat") + ") · Ready for Master Bounce")
  : ("Backing beat: Active Beat Lab Groove (" + CFG.bpm + " BPM) · Ready for Master Bounce");

let actx = null;
let decodedVocal = null;
let decodedCustomBeat = null;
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
    const s = actx.createBufferSource();
    s.buffer = silent;
    s.connect(actx.destination);
    s.start(0);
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
  const rate = ac.sampleRate;
  const length = Math.floor(rate * seconds);
  const impulse = ac.createBuffer(2, length, rate);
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

function trigBeatStep(ac, dest, nBuf, step, t, stepDur) {{
  const d = CFG.drum, m = CFG.melody;
  if (d.kick[step]) {{
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = "sine"; o.frequency.setValueAtTime(155, t); o.frequency.exponentialRampToValueAtTime(44, t + 0.09);
    g.gain.setValueAtTime(0.9, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.30);
    o.connect(g); g.connect(dest); o.start(t); o.stop(t + 0.32);
  }}
  if (d.snare[step]) {{
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = nBuf; f.type = "highpass"; f.frequency.value = 1400;
    g.gain.setValueAtTime(0.46, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.14);
    s.connect(f); f.connect(g); g.connect(dest); s.start(t); s.stop(t + 0.15);
  }}
  if (d.hat[step]) {{
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = nBuf; f.type = "highpass"; f.frequency.value = 6800;
    g.gain.setValueAtTime(0.20, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.045);
    s.connect(f); f.connect(g); g.connect(dest); s.start(t); s.stop(t + 0.05);
  }}
  if (m.bass[step]) {{
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = "triangle"; o.frequency.setValueAtTime(midiToFreq(CFG.rootMidi - 12 + (m.bass_notes[step] || 0)), t);
    g.gain.setValueAtTime(0.46, t); g.gain.exponentialRampToValueAtTime(0.001, t + Math.max(0.25, stepDur * 2.2));
    o.connect(g); g.connect(dest); o.start(t); o.stop(t + Math.max(0.27, stepDur * 2.3));
  }}
  if (m.chord[step]) {{
    const root = CFG.rootMidi + 12 + (m.chord_roots[step] || 0);
    const f = ac.createBiquadFilter(), g = ac.createGain();
    f.type = "lowpass"; f.frequency.value = 1650;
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
  const hp = ac.createBiquadFilter();
  hp.type = "highpass";
  hp.frequency.value = chkRadio.checked ? 360 : 85;

  const lp = ac.createBiquadFilter();
  lp.type = "lowpass";
  lp.frequency.value = chkRadio.checked ? 2600 : 18500;

  const eq = ac.createBiquadFilter();
  eq.type = "peaking";
  eq.frequency.value = 3400;
  eq.Q.value = 1.1;
  eq.gain.value = chkEq.checked ? 4.5 : 0.0;

  const comp = ac.createDynamicsCompressor();
  comp.threshold.value = -16;
  comp.ratio.value = 4.5;
  comp.attack.value = 0.005;
  comp.release.value = 0.12;

  const dry = ac.createGain();
  dry.gain.value = 0.92;

  // Wide Hook Stereo Doubler (Haas L/R micro-spread)
  const dL = ac.createDelay(0.1); dL.delayTime.value = 0.011;
  const dR = ac.createDelay(0.1); dR.delayTime.value = 0.023;
  const merger = ac.createChannelMerger(2);
  const dblGain = ac.createGain();
  dblGain.gain.value = chkDouble.checked ? 0.36 : 0.0;

  // Reverb Convolver
  const conv = ac.createConvolver();
  const [sec, dec] = roomParams(roomSel.value);
  conv.buffer = makeImpulse(ac, sec, dec);
  const rGain = ac.createGain();
  rGain.gain.value = Number(revSlider.value) / 100;

  // BPM Slap Delay
  const del = ac.createDelay(1.6);
  del.delayTime.value = Math.min(1.4, (60.0 / CFG.bpm) * Number(delaySub.value));
  const delFb = ac.createGain(); delFb.gain.value = 0.28;
  const delFilt = ac.createBiquadFilter(); delFilt.type = "lowpass"; delFilt.frequency.value = 2600;
  const dlGain = ac.createGain();
  dlGain.gain.value = Number(delSlider.value) / 100;

  const vOut = ac.createGain();
  vOut.gain.value = Number(gainSlider.value) / 100;

  srcNode.connect(hp);
  hp.connect(lp);
  lp.connect(eq);
  eq.connect(comp);

  comp.connect(dry);
  dry.connect(vOut);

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
  btnPlay.textContent = "Vocal Solo FX";
  btnPlay.classList.remove("playing");
  btnMix.textContent = "Play Beat + Vocal";
  btnMix.classList.remove("playing");
}}

async function playTake(withBeat) {{
  unlockAudioSync();
  if (isPlaying) {{ stopTake(); return; }}
  statusLine.textContent = "Loading studio audio...";
  if (!decodedVocal) decodedVocal = await decodeBase64Audio(actx, CFG.wavB64);
  if (withBeat && CFG.customBeatB64 && !decodedCustomBeat) {{
    decodedCustomBeat = await decodeBase64Audio(actx, CFG.customBeatB64);
  }}

  const master = actx.createGain();
  const limiter = actx.createDynamicsCompressor();
  limiter.threshold.value = -3; limiter.ratio.value = 10;
  analyser = actx.createAnalyser();
  analyser.fftSize = 256;
  master.connect(limiter); limiter.connect(analyser); analyser.connect(actx.destination);

  const vSrc = actx.createBufferSource();
  vSrc.buffer = decodedVocal;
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
    btnMix.textContent = "Stop Mix";
    btnMix.classList.add("playing");
    if (decodedCustomBeat) {{
      const bSrc = actx.createBufferSource();
      bSrc.buffer = decodedCustomBeat;
      bSrc.loop = true;
      bSrc.connect(beatBus);
      bSrc.start(baseStart);
      activeBeatSrc = bSrc;
    }} else {{
      beatStep = 0;
      beatNextTime = baseStart;
      const stepDur = 60.0 / CFG.bpm / 4.0;
      beatTimer = setInterval(() => {{
        if (!isPlaying) return;
        while (beatNextTime < actx.currentTime + 0.12) {{
          trigBeatStep(actx, beatBus, noiseBuf, beatStep, beatNextTime, stepDur);
          beatNextTime += stepDur;
          beatStep = (beatStep + 1) % 16;
        }}
      }}, 25);
    }}
  }} else {{
    btnPlay.textContent = "Stop Solo";
    btnPlay.classList.add("playing");
  }}

  statusLine.textContent = "";
  vSrc.start(vocalStart, Math.min(vocalOffset, Math.max(0, decodedVocal.duration - 0.05)));
}}

function encodeWavStereo(audioBuffer) {{
  const numCh = audioBuffer.numberOfChannels;
  const len = audioBuffer.length;
  const sr = audioBuffer.sampleRate;
  const dataBytes = len * numCh * 2;
  const buf = new ArrayBuffer(44 + dataBytes);
  const view = new DataView(buf);
  const writeStr = (off, str) => {{ for (let i = 0; i < str.length; i++) view.setUint8(off + i, str.charCodeAt(i)); }};
  writeStr(0, "RIFF");
  view.setUint32(4, 36 + dataBytes, true);
  writeStr(8, "WAVE");
  writeStr(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, numCh, true);
  view.setUint32(24, sr, true);
  view.setUint32(28, sr * numCh * 2, true);
  view.setUint16(32, numCh * 2, true);
  view.setUint16(34, 16, true);
  writeStr(36, "data");
  view.setUint32(40, dataBytes, true);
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
  unlockAudioSync();
  const oldTxt = btnBounce.textContent;
  btnBounce.textContent = "Mastering .WAV...";
  btnBounce.disabled = true;
  statusLine.textContent = "Rendering stereo 44.1 kHz master mix (Beat + FX Vocal)...";
  try {{
    if (!decodedVocal) decodedVocal = await decodeBase64Audio(actx, CFG.wavB64);
    if (CFG.customBeatB64 && !decodedCustomBeat) {{
      decodedCustomBeat = await decodeBase64Audio(actx, CFG.customBeatB64);
    }}
    const sr = 44100;
    const nudgeSec = Number(nudgeSlider.value) / 1000.0;
    const totalSec = Math.min(180, decodedVocal.duration + Math.max(0, nudgeSec) + 2.2);
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const off = new OAC(2, Math.ceil(totalSec * sr), sr);

    const master = off.createGain();
    const limiter = off.createDynamicsCompressor();
    limiter.threshold.value = -2.5; limiter.ratio.value = 12;
    master.connect(limiter); limiter.connect(off.destination);

    // Vocal chain
    const vSrc = off.createBufferSource();
    vSrc.buffer = decodedVocal;
    buildVocalChain(off, vSrc, master);
    const vStart = 0.04 + Math.max(0, nudgeSec);
    const vOffset = Math.max(0, -nudgeSec);
    vSrc.start(vStart, Math.min(vOffset, Math.max(0, decodedVocal.duration - 0.05)));

    // Beat bed
    const bGain = off.createGain();
    bGain.gain.value = (Number(beatSlider.value) / 100) * 0.72;
    bGain.connect(master);

    if (decodedCustomBeat) {{
      const bSrc = off.createBufferSource();
      bSrc.buffer = decodedCustomBeat;
      bSrc.loop = true;
      bSrc.connect(bGain);
      bSrc.start(0.04);
      bSrc.stop(totalSec - 0.05);
    }} else {{
      const nBuf = makeNoiseBuf(off);
      const stepDur = 60.0 / CFG.bpm / 4.0;
      const totalSteps = Math.ceil((totalSec - 0.4) / stepDur);
      for (let i = 0; i < totalSteps; i++) {{
        trigBeatStep(off, bGain, nBuf, i % 16, 0.04 + i * stepDur, stepDur);
      }}
    }}

    const rendered = await off.startRendering();
    const blob = encodeWavStereo(rendered);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "jets_sound_rocket_master_mix.wav";
    document.body.appendChild(a);
    a.click();
    setTimeout(() => {{ URL.revokeObjectURL(url); a.remove(); }}, 1800);
    statusLine.textContent = "Master mix downloaded! Ready to share or drop into CapCut/TikTok.";
  }} catch (err) {{
    statusLine.textContent = "Bounce hit a snag: " + String(err);
  }} finally {{
    btnBounce.textContent = oldTxt;
    btnBounce.disabled = false;
  }}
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
btnBounce.addEventListener("click", bounceMasterMixWav);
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
