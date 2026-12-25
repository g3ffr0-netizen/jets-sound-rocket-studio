"""Studio Lock-In Zone: Stereo Binaural Beats, Warm Brown Noise, Sprint Timer & Freestyle Word Flash."""

from __future__ import annotations


def binaural_zone_html() -> str:
    """Return a zero-CDN stereo Web Audio Binaural Focus + Sprint Timer + Freestyle Word Flash deck."""
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<style>
  :root {
    --bg: #0b0e14;
    --panel: #141923;
    --panel2: #1c2434;
    --border: #283246;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --accent: #7c3aed;
    --cyan: #06b6d4;
    --orange: #f97316;
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body {
    margin: 0;
    padding: 8px;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    touch-action: manipulation;
  }
  .zone {
    background: linear-gradient(180deg, #141b29 0%, #0e131d 100%);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 12px;
  }
  .card {
    background: rgba(11, 14, 20, 0.65);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .title { font-size: 14px; font-weight: 800; }
  .badge {
    font-size: 11px;
    color: #bae6fd;
    background: rgba(6, 182, 212, 0.16);
    border: 1px solid rgba(6, 182, 212, 0.35);
    border-radius: 999px;
    padding: 3px 9px;
    font-weight: 600;
  }
  .modes {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
  }
  .mode-btn {
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--text);
    border-radius: 9px;
    padding: 8px 5px;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    text-align: center;
  }
  .mode-btn.active {
    background: rgba(124, 58, 237, 0.3);
    border-color: #8b5cf6;
  }
  .mode-btn span {
    display: block;
    font-size: 10px;
    color: var(--muted);
    font-weight: 500;
    margin-top: 2px;
  }
  .slider-row { display: flex; flex-direction: column; gap: 3px; }
  .slider-meta {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--muted);
  }
  .slider-meta strong { color: var(--text); }
  input[type="range"] { width: 100%; }
  .btn {
    border: 1px solid var(--border);
    background: var(--panel2);
    color: var(--text);
    border-radius: 9px;
    padding: 9px 13px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }
  .btn-go {
    background: linear-gradient(135deg, #0891b2, #0e7490);
    border-color: #22d3ee;
  }
  .btn-purple {
    background: linear-gradient(135deg, #7c3aed, #6d28d9);
    border-color: #a78bfa;
  }
  .btn-go.on, .btn-purple.on {
    background: linear-gradient(135deg, #dc2626, #b91c1c);
    border-color: #ef4444;
  }
  .timer-display {
    font-size: 36px;
    font-weight: 800;
    text-align: center;
    letter-spacing: 0.04em;
    font-variant-numeric: tabular-nums;
    color: var(--orange);
    padding: 4px 0;
  }
  .word-box {
    background: #070a10;
    border: 1px solid #263144;
    border-radius: 10px;
    padding: 12px 10px 16px 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }
  .word-watermark {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #a78bfa;
    opacity: 0.9;
  }
  .word-display {
    font-size: 28px;
    font-weight: 900;
    text-align: center;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #fde047;
  }
  .sprint-goal { text-align: center; font-size: 12px; color: var(--muted); }
  .row-btns { display: flex; gap: 6px; justify-content: center; flex-wrap: wrap; }
  .mini { padding: 6px 9px; font-size: 11px; }
  .note { font-size: 11px; color: var(--muted); line-height: 1.4; }
</style>
</head>
<body>
<div class="zone">
  <div class="card">
    <div class="head">
      <div class="title">Stereo Focus Soundscape</div>
      <div class="badge">Headphones On</div>
    </div>

    <div class="modes">
      <button class="mode-btn active" data-hz="14" type="button">14 Hz Beta<span>Write &amp; Lock</span></button>
      <button class="mode-btn" data-hz="10" type="button">10 Hz Alpha<span>Flow State</span></button>
      <button class="mode-btn" data-hz="6" type="button">6 Hz Theta<span>Chill Unwind</span></button>
    </div>

    <div class="slider-row">
      <div class="slider-meta"><span>Binaural Tone</span><strong id="binVal">35%</strong></div>
      <input id="binSlider" type="range" min="0" max="75" value="35" />
    </div>
    <div class="slider-row">
      <div class="slider-meta"><span>Warm Brown Noise</span><strong id="brnVal">45%</strong></div>
      <input id="brnSlider" type="range" min="0" max="85" value="45" />
    </div>
    <div class="slider-row">
      <div class="slider-meta"><span>Vinyl Crackle</span><strong id="vinVal">20%</strong></div>
      <input id="vinSlider" type="range" min="0" max="75" value="20" />
    </div>

    <button id="btnAudio" class="btn btn-go" type="button">Start Focus Soundscape</button>
    <div class="note">Stereo headphones split L/R carrier tones (200 Hz vs 200+Hz) cleanly.</div>
  </div>

  <div class="card">
    <div class="head">
      <div class="title">Freestyle Word Flash</div>
      <div class="badge">Warm-Up Drill</div>
    </div>

    <div class="word-box">
      <div id="flashWatermark" class="word-watermark">SOUND ROCKET · 4s FLASH</div>
      <div id="flashWord" class="word-display">SPOTLIGHT</div>
    </div>
    <div class="sprint-goal">Spit 1–2 bars hitting each word before it flips.</div>

    <div class="row-btns">
      <button class="btn mini" data-sec="4" type="button">Fast (4s)</button>
      <button class="btn mini" data-sec="8" type="button">Pocket (8s)</button>
      <button id="btnNextWord" class="btn mini" type="button">Next Word</button>
    </div>

    <button id="btnFlash" class="btn btn-purple" type="button">Start Word Flash</button>
  </div>

  <div class="card">
    <div class="head">
      <div class="title">Studio Sprint Timer</div>
      <div class="badge">Beat + 8 Bars</div>
    </div>

    <div id="clock" class="timer-display">15:00</div>
    <div id="goalText" class="sprint-goal">Mission: lock 1 beat loop + lay 8 fresh bars before the bell.</div>

    <div class="row-btns">
      <button class="btn mini" data-min="5" type="button">5m Warm-Up</button>
      <button class="btn mini" data-min="15" type="button">15m Sprint</button>
      <button class="btn mini" data-min="25" type="button">25m Deep Cut</button>
    </div>

    <div class="row-btns">
      <button id="btnStartTimer" class="btn btn-go" type="button">Start Sprint</button>
      <button id="btnResetTimer" class="btn" type="button">Reset</button>
    </div>
  </div>
</div>

<script>
let ctx = null;
let running = false;
let beatHz = 14;
let leftOsc = null, rightOsc = null, binGain = null;
let brownSrc = null, brownGain = null;
let vinylSrc = null, vinylGain = null;

const btnAudio = document.getElementById("btnAudio");
const binSlider = document.getElementById("binSlider");
const brnSlider = document.getElementById("brnSlider");
const vinSlider = document.getElementById("vinSlider");
const binVal = document.getElementById("binVal");
const brnVal = document.getElementById("brnVal");
const vinVal = document.getElementById("vinVal");

function makeBrownBuffer(ac) {
  const len = ac.sampleRate * 4;
  const buf = ac.createBuffer(1, len, ac.sampleRate);
  const out = buf.getChannelData(0);
  let last = 0.0;
  for (let i = 0; i < len; i++) {
    const white = Math.random() * 2 - 1;
    out[i] = (last + 0.02 * white) / 1.02;
    last = out[i];
    out[i] *= 2.8;
  }
  return buf;
}

function makeVinylBuffer(ac) {
  const len = ac.sampleRate * 4;
  const buf = ac.createBuffer(1, len, ac.sampleRate);
  const out = buf.getChannelData(0);
  for (let i = 0; i < len; i++) {
    const r = Math.random();
    out[i] = r > 0.9985 ? (Math.random() * 1.4 - 0.7) : (Math.random() * 0.02 - 0.01);
  }
  return buf;
}

function syncAudioLevels() {
  binVal.textContent = binSlider.value + "%";
  brnVal.textContent = brnSlider.value + "%";
  vinVal.textContent = vinSlider.value + "%";
  if (!ctx || !running) return;
  binGain.gain.setTargetAtTime((Number(binSlider.value) / 100) * 0.16, ctx.currentTime, 0.04);
  brownGain.gain.setTargetAtTime((Number(brnSlider.value) / 100) * 0.30, ctx.currentTime, 0.04);
  vinylGain.gain.setTargetAtTime((Number(vinSlider.value) / 100) * 0.25, ctx.currentTime, 0.04);
  if (rightOsc) rightOsc.frequency.setTargetAtTime(200 + beatHz, ctx.currentTime, 0.05);
}

function startAudio() {
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!ctx) ctx = new AC();
  if (ctx.state === "suspended") ctx.resume();
  try {
    const silent = ctx.createBuffer(1, 1, ctx.sampleRate);
    const s = ctx.createBufferSource();
    s.buffer = silent;
    s.connect(ctx.destination);
    s.start(0);
  } catch (e) {}

  const merger = ctx.createChannelMerger(2);
  leftOsc = ctx.createOscillator();
  rightOsc = ctx.createOscillator();
  leftOsc.type = "sine";
  rightOsc.type = "sine";
  leftOsc.frequency.value = 200;
  rightOsc.frequency.value = 200 + beatHz;

  binGain = ctx.createGain();
  binGain.gain.value = (Number(binSlider.value) / 100) * 0.16;

  leftOsc.connect(merger, 0, 0);
  rightOsc.connect(merger, 0, 1);
  merger.connect(binGain);
  binGain.connect(ctx.destination);

  brownSrc = ctx.createBufferSource();
  brownSrc.buffer = makeBrownBuffer(ctx);
  brownSrc.loop = true;
  const lp = ctx.createBiquadFilter();
  lp.type = "lowpass";
  lp.frequency.value = 460;
  brownGain = ctx.createGain();
  brownGain.gain.value = (Number(brnSlider.value) / 100) * 0.30;
  brownSrc.connect(lp); lp.connect(brownGain); brownGain.connect(ctx.destination);

  vinylSrc = ctx.createBufferSource();
  vinylSrc.buffer = makeVinylBuffer(ctx);
  vinylSrc.loop = true;
  const hp = ctx.createBiquadFilter();
  hp.type = "bandpass";
  hp.frequency.value = 2400;
  vinylGain = ctx.createGain();
  vinylGain.gain.value = (Number(vinSlider.value) / 100) * 0.25;
  vinylSrc.connect(hp); hp.connect(vinylGain); vinylGain.connect(ctx.destination);

  leftOsc.start(); rightOsc.start();
  brownSrc.start(); vinylSrc.start();

  running = true;
  btnAudio.textContent = "Stop Soundscape";
  btnAudio.classList.add("on");
}

function stopAudio() {
  [leftOsc, rightOsc, brownSrc, vinylSrc].forEach(node => {
    if (node) { try { node.stop(); } catch (e) {} }
  });
  leftOsc = rightOsc = brownSrc = vinylSrc = null;
  running = false;
  btnAudio.textContent = "Start Focus Soundscape";
  btnAudio.classList.remove("on");
}

btnAudio.addEventListener("click", () => running ? stopAudio() : startAudio());
binSlider.addEventListener("input", syncAudioLevels);
brnSlider.addEventListener("input", syncAudioLevels);
vinSlider.addEventListener("input", syncAudioLevels);

document.querySelectorAll(".mode-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    beatHz = Number(btn.dataset.hz || 14);
    syncAudioLevels();
  });
});

// Freestyle Word Flash Drill
const CUE_WORDS = [
  "SPOTLIGHT", "GRAVITY", "MIDNIGHT", "CONCRETE", "ROCKET", "SYMPHONY",
  "EMPIRE", "THUNDER", "STATIC", "HORIZON", "CROWN", "PHANTOM",
  "VELOCITY", "COASTLINE", "MIRROR", "CURTAIN", "IGNITION", "DIAMOND",
  "FREQUENCY", "SHADOW", "PRESSURE", "AFTERGLOW", "TITAN", "RESONANCE"
];
let flashSec = 4;
let flashInterval = null;
const flashEl = document.getElementById("flashWord");
const flashMark = document.getElementById("flashWatermark");
const btnFlash = document.getElementById("btnFlash");

function pickNextWord() {
  const cur = flashEl.textContent;
  let next = cur;
  while (next === cur) next = CUE_WORDS[Math.floor(Math.random() * CUE_WORDS.length)];
  flashEl.textContent = next;
}

function stopFlash() {
  if (flashInterval) clearInterval(flashInterval);
  flashInterval = null;
  btnFlash.textContent = "Start Word Flash";
  btnFlash.classList.remove("on");
}

btnFlash.addEventListener("click", () => {
  if (flashInterval) { stopFlash(); return; }
  pickNextWord();
  btnFlash.textContent = "Stop Word Flash (" + flashSec + "s)";
  btnFlash.classList.add("on");
  flashInterval = setInterval(pickNextWord, flashSec * 1000);
});
document.getElementById("btnNextWord").addEventListener("click", pickNextWord);
document.querySelectorAll("[data-sec]").forEach(btn => {
  btn.addEventListener("click", () => {
    flashSec = Number(btn.dataset.sec || 4);
    if (flashMark) flashMark.textContent = "SOUND ROCKET · " + flashSec + "s FLASH";
    if (flashInterval) {
      stopFlash();
      btnFlash.click();
    }
  });
});

// Sprint Timer
let totalSeconds = 15 * 60;
let remaining = totalSeconds;
let timerInterval = null;

const clockEl = document.getElementById("clock");
const goalEl = document.getElementById("goalText");
const btnStartTimer = document.getElementById("btnStartTimer");
const btnResetTimer = document.getElementById("btnResetTimer");

function renderClock() {
  const m = Math.floor(remaining / 60);
  const s = remaining % 60;
  clockEl.textContent = String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
}

function playBell() {
  const AC = window.AudioContext || window.webkitAudioContext;
  const ac = ctx || new AC();
  const osc = ac.createOscillator();
  const g = ac.createGain();
  osc.type = "sine";
  osc.frequency.value = 528;
  g.gain.setValueAtTime(0.25, ac.currentTime);
  g.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + 1.2);
  osc.connect(g); g.connect(ac.destination);
  osc.start(); osc.stop(ac.currentTime + 1.25);
}

function stopTimer() {
  if (timerInterval) clearInterval(timerInterval);
  timerInterval = null;
  btnStartTimer.textContent = "Start Sprint";
  btnStartTimer.classList.remove("on");
}

btnStartTimer.addEventListener("click", () => {
  if (timerInterval) { stopTimer(); return; }
  if (remaining <= 0) remaining = totalSeconds;
  btnStartTimer.textContent = "Pause Sprint";
  btnStartTimer.classList.add("on");
  timerInterval = setInterval(() => {
    remaining--;
    renderClock();
    if (remaining <= 0) {
      stopTimer();
      playBell();
      goalEl.textContent = "Sprint complete! Bounce your master mix or lock in 8 more bars.";
    }
  }, 1000);
});

btnResetTimer.addEventListener("click", () => {
  stopTimer();
  remaining = totalSeconds;
  goalEl.textContent = "Mission: lock 1 beat loop + lay 8 fresh bars before the bell.";
  renderClock();
});

document.querySelectorAll("[data-min]").forEach(btn => {
  btn.addEventListener("click", () => {
    stopTimer();
    totalSeconds = Number(btn.dataset.min || 15) * 60;
    remaining = totalSeconds;
    renderClock();
  });
});

renderClock();
</script>
</body>
</html>"""
