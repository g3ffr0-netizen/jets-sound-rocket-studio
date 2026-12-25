# Jet's Sound Rocket Studio

An iPhone- and desktop-ready browser hip-hop beat mixer, AI lyric co-writer, multi-section song builder, vocal FX booth with 1-click Master Mix `.WAV` bounce, and stereo focus zone built with Streamlit and pure Web Audio API (zero external CDN dependencies).

## Features
- **🎛️ Beat Lab Pro**: Mix drums from 7 genres (*Aussie / UK Drill*, *Sydney / Melb Grime 140*, *Trap 808*, *Dark Opera-Rap*, *West Coast G-Funk*, *90s Boom Bap*, *Lo-Fi Chill*) with 5 Melody/808 engines (*Dark Operatic Strings*, *Moody Piano*, *Sub-808 Glide*, *G-Funk High Whistle*, *Warm Synth Pad*), **808 Grit saturation**, live **Drop Drums / Underwater Filter / Reload** performance FX, **Export 8-Bar Beat (.WAV)**, and a visual-pulse **BPM Teleprompter**.
- **✍️ Bars & Song Builder**: Flip keywords into 3 distinct pockets, match syllable counts with *Finish My Bar*, tighten rough notes with *Polish Freestyle*, generate multisyllabic rhyme banks (`gemini-3.5-flash-lite` + offline fallback), organize **[Hook] / [Verse 1] / [Verse 2] / [Bridge / Outro]**, inspect your **Rhyme & Cadence Radar**, and beam any section straight to the booth teleprompter.
- **🎙️ Vocal Booth & Master Bounce**: Record 44.1 kHz studio WAV vocals over the Beat Lab groove or **upload any custom `.mp3` / `.wav` beat**, adjust **Vocal Pocket Nudge (ms)** for AirPods latency, apply **Dry Booth / Studio Plate / Opera Hall** reverb, **BPM Slap Delay**, **Wide Hook Stereo Doubler**, **Radio Intro Filter**, and **Clarity EQ**, then export a finished stereo **Master Mix (.WAV)** in one tap.
- **🎧 Studio Lock-In Zone**: Stereo **Binaural Beats** (`14 Hz Beta` / `10 Hz Alpha` / `6 Hz Theta`), **Warm Brown Noise**, **Vinyl Crackle**, **Freestyle Word Flash Drill**, and a **Studio Sprint Timer**.

## Run Locally (Windows PowerShell)
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m streamlit run app.py
```

### Optional Environment Variables / Streamlit Secrets
- `GEMINI_API_KEY`: Enables live `gemini-3.5-flash-lite` AI lyric co-writing (without it, the offline studio helper runs automatically).
- `GEMINI_MODEL`: Overrides the Gemini model (defaults to `gemini-3.5-flash-lite`).
- `APP_PASSWORD`: Enables the Studio Pass login screen (leave unset for instant local access; set e.g. `JET2027` when deployed online).

## Run Tests
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m unittest discover -s tests -v
```
