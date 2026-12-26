# Jet's Sound Rocket Studio (v3.5 — iPhone-First + Rocket Pro)

An iPhone- and desktop-ready browser hip-hop beat mixer, Scale-Lock Auto-Tune vocal FX booth with AirPods Sync Offset & 1-click Master Mix `.WAV` bounce, AI lyric co-writer & song builder, portable Album Vault, and stereo focus zone with TikTok-ready `SOUND ROCKET · 4s FLASH` freestyle drill.

## Features
- **🎛️ Beat Lab (iPhone-First)**: Single clean control strip (no duplicate controls) with 8 Drum DNAs (incl. **Country-Trap / Outlaw** 88 BPM) × 6 Melody/808 engines (incl. **Country Banjo / Twang**) across 3 Studio Kit Voicings, **808 Grit saturation**, **4 Rocket Pro Breakdown Styles** (*Strip to Melody + 808*, *Half-Time Heavy Drop*, *Snare Riser Build*, *Acapella Punchline Stop*), live **DARK FILTER / RELOAD** pads, **Export 8-Bar Beat (.WAV)**, and a visual-pulse **BPM Teleprompter** auto-fitted for mobile screens.
- **🎤 Voice Enhancers & Changers**: Hard Auto-Tune ("Cher / Travis" 100%), $1k Studio Mic Enhancer, Deep Drill / Chopped (-4 st), Hook Harmonizer (+3rd stack), and Robot / Vocoder FX — all baked into the Master Mix `.WAV`.
- **✍️ Bars & Song Builder**: Flip keywords into 3 pockets, *Finish My Bar*, *Polish Freestyle*, multisyllabic rhyme banks (`gemini-3.5-flash-lite` + offline helper), **[Hook] / [Verse 1] / [Verse 2] / [Bridge / Outro]**, and **Rhyme & Cadence Radar**.
- **🎙️ iPhone Vocal Booth, Auto-Tune & Master Bounce**: Synchronous iOS Safari/Chrome Web Audio unlock, `audio/mp4` → `audio/aac` → `audio/webm` codec detection + iPhone Voice Memo import, **Headphone / AirPods Sync Offset (-250ms to +250ms)**, **YIN + TD-PSOLA Scale-Lock Auto-Tune** (15s free preview; full track on Rocket Pro), **Opera Hall / Plate Reverb**, **BPM Slap Delay**, **Wide Hook Stereo Doubler**, and non-silent auto-normalized **Master Mix (.WAV)** export.
- **🎧 Studio Lock-In Zone**: Stereo **Binaural Beats** (`14 Hz Beta` / `10 Hz Alpha` / `6 Hz Theta`), **Warm Brown Noise**, **Vinyl Crackle**, **`SOUND ROCKET · 4s FLASH` Freestyle Word Flash**, and **5m / 15m / 25m Sprint Timer**.
- **🔁 4-Track Live Loop Station**: Boss RC-505-style 4-layer looper (*Beatbox/Perc*, *Bass/Rhythm*, *Main Hook/Lead*, *Ad-Libs/Harmony*) with auto-trim & BPM bar-quantization (`1 / 2 / 4` bars), live glowing mute pads, per-track faders, metronome click, and 1-click **Bounce 4-Track Loop Mix (.WAV)**.
- **🚀 Free vs. Rocket Pro (A$5.99/mo)**: Free tier stays generous (3 starter Beat DNAs, 15s live Auto-Tune preview, Word Flash, Sprint Timer, 1 Vault track) while Rocket Pro unlocks full-track Auto-Tune, Master & 8-Bar `.WAV` exports, all 7 Beat DNAs & 3 Kits, and unlimited Album Vault saves — with Apple Pay / Card / Link Stripe checkout and Jet's Studio Owner VIP pass always working.

## Run Locally (Windows PowerShell)
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m streamlit run app.py
```

### Mint Your Clean Recurring A$5.99/mo Sandbox Payment Link
```powershell
py -3.14 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio\scripts\create_stripe_payment_link.py'
```

## Run Tests
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m unittest discover -s tests -v
```
