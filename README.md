# Jet's Sound Rocket Studio (v3)

An iPhone- and desktop-ready browser hip-hop beat mixer, Scale-Lock Auto-Tune vocal FX booth with 1-click Master Mix `.WAV` bounce, AI lyric co-writer & song builder, portable Album Vault (`.rocket.json`), and stereo focus zone built with Streamlit and pure Web Audio API (zero external CDN dependencies).

## Features
- **🎛️ Beat Lab v3**: Mix 7 Drum DNAs × 5 Melody/808 engines across **3 Studio Kit Voicings** (*Heavy 808 Studio*, *Dusty Vinyl Crate*, *Opera Hall Stage*) featuring layered transient kicks, triple-flam studio claps, true 6-oscillator metallic TR-808 hats, multi-harmonic piano/strings, **808 Grit saturation**, live **Drop Drums / Dark Filter / Reload** performance FX, and **Export 8-Bar Beat (.WAV)**.
- **✍️ Bars & Song Builder**: Flip keywords into 3 pockets, match syllables with *Finish My Bar*, tighten rough notes with *Polish Freestyle*, pull multisyllabic rhyme banks (`gemini-3.5-flash-lite` + offline fallback), organize **[Hook] / [Verse 1] / [Verse 2] / [Bridge / Outro]**, and inspect end-rhymes via the **Rhyme & Cadence Radar**.
- **🎙️ Vocal Booth, Scale-Lock Auto-Tune & Master Bounce**: Record 44.1 kHz studio WAV vocals over the Beat Lab groove or **upload any custom `.mp3` / `.wav` beat**, lock vocals to the active key with built-in **YIN Scale-Lock Auto-Tune** (*Subtle 45%* / *Melodic Rap 80%* / *Hard Snap 100%*), dial in **AirPods Pocket Nudge (ms)**, **Dry Booth / Studio Plate / Opera Hall** reverb, **BPM Slap Delay**, **Wide Hook Stereo Doubler**, and **Radio Intro Filter**, and export a finished stereo **Master Mix (.WAV)** in one tap.
- **💾 Album Vault & Portable Projects**: Switch between multiple tracks in-session and back up/restore complete studio projects as `.rocket.json` straight in iPhone Files.
- **🎧 Studio Lock-In Zone**: Stereo **Binaural Beats** (`14 Hz Beta` / `10 Hz Alpha` / `6 Hz Theta`), **Warm Brown Noise**, **Vinyl Crackle**, **Freestyle Word Flash Drill**, and a **Studio Sprint Timer**.

## Run Locally (Windows PowerShell)
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m streamlit run app.py
```

### Optional Environment Variables / Streamlit Secrets
- `GEMINI_API_KEY`: Enables live `gemini-3.5-flash-lite` AI lyric co-writing (without it, the offline studio helper runs automatically).
- `GEMINI_MODEL`: Overrides the Gemini model (defaults to `gemini-3.5-flash-lite`).
- `APP_PASSWORD`: Enables the Studio Pass login screen for private sessions (e.g. `JET2027`).
- `STUDIO_PASS_CODES`: Optional multi-member pass list for collaborators or paying members (`CODE1:Member1,CODE2:Member2`).
- `STRIPE_PAYMENT_LINK`: Optional Stripe Checkout link shown on the login screen only when configured.

## Run Tests
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m unittest discover -s tests -v
```
