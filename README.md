# Jet's Sound Rocket Studio

A browser-based hip-hop beat mixer, AI lyric co-writer, vocal booth with live Web Audio studio FX, and stereo focus zone built with Streamlit and pure Web Audio API (zero external CDN dependencies).

## Features
- **Beat Lab (`🎛️ Beat Lab`)**: Mix drums from one genre (*Aussie / UK Drill*, *Trap 808*, *90s Boom Bap*, *Lo-Fi Chill*, *Dark Opera-Rap*) with melodies/808s from another (*Dark Operatic Strings*, *Moody Piano*, *Sub-808 Glide*, *Warm Synth Pad*), customize the 16-step sequencer grid, and rehearse with the BPM-synced teleprompter.
- **Bars & Rhymes (`✍️ Bars & Rhymes`)**: Flip keywords into 3 distinct bar/hook options, match syllable pockets with *Finish My Bar*, build multisyllabic/slant rhyme banks (powered by `gemini-3.5-flash-lite` with an instant offline studio helper fallback), and send chosen bars straight to the booth teleprompter.
- **Vocal Booth & Zone (`🎙️ Booth & Zone`)**: Record 44.1 kHz studio WAV vocal takes directly from phone or desktop, save multiple takes into the Take Bin, audition them live through Dry Booth / Studio Plate / Opera Hall reverb, BPM-synced slap delay, and Clarity EQ, plus a stereo Binaural + Brown Noise + 15-minute Studio Sprint Zone.

## Run Locally (Windows PowerShell)
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m streamlit run app.py
```

### Optional Environment Variables
- `GEMINI_API_KEY`: Enables live `gemini-3.5-flash-lite` AI lyric co-writing (without it, the built-in offline studio helper runs automatically).
- `GEMINI_MODEL`: Overrides the Gemini model (defaults to `gemini-3.5-flash-lite`).
- `APP_PASSWORD`: Enables a lightweight Studio Pass login screen (leave unset for instant local access; set e.g. `JET2027` when deployed online).

## Run Tests
```powershell
Set-Location 'C:\Users\Owner\.gemini\antigravity\scratch\jets-sound-rocket-studio'
py -3.14 -m unittest discover -s tests -v
```
