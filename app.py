"""Jet's Sound Rocket Studio — Beat Lab, AI Bars & Rhymes, Vocal Booth & Studio Zone."""

from __future__ import annotations

import hashlib
import hmac
import os
from datetime import datetime
from typing import Any

import streamlit as st

from studio.beat_engine import DRUM_PRESETS, KEY_ROOT_MIDI, MELODY_PRESETS, beat_studio_html
from studio.focus_zone import binaural_zone_html
from studio.lyric_engine import (
    DEFAULT_GEMINI_MODEL,
    MOOD_OPTIONS,
    STYLE_OPTIONS,
    count_syllables_rough,
    extract_clean_bars,
    finish_bar,
    generate_bars,
    generate_rhyme_bank,
    parse_keywords,
    resolve_gemini_api_key,
    resolve_gemini_model,
)
from studio.vocal_booth import encode_audio_b64, vocal_fx_player_html

DEFAULT_TELEPROMPTER = (
    "Headphones tight when the bass hits the floor\n"
    "Came from the coast, now we kickin' down the door\n"
    "Count four beats 'til I step in the light\n"
    "Sound Rocket launchin' every time the drums strike"
)


def _get_secret_or_env(name: str) -> str:
    """Safely read a config secret from env vars first, then st.secrets."""
    env_val = os.getenv(name, "").strip()
    if env_val:
        return env_val
    try:
        val = st.secrets.get(name, "")
        return str(val).strip() if val else ""
    except Exception:
        return ""


def _init_session_state() -> None:
    defaults: dict[str, Any] = {
        "studio_unlocked": False,
        "drum_dna": "Aussie / UK Drill",
        "melody_dna": "Dark Operatic Strings",
        "studio_key": "C Minor",
        "studio_bpm": 142,
        "teleprompter_text": DEFAULT_TELEPROMPTER,
        "ai_output": "",
        "ai_mode_label": "",
        "takes": [],
        "selected_take_idx": 0,
        "last_audio_digest": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _render_studio_pass_gate(required_pass: str) -> bool:
    """Render lightweight studio pass gate when APP_PASSWORD is configured."""
    if not required_pass:
        return True
    if st.session_state.get("studio_unlocked"):
        return True

    st.title("Jet's Sound Rocket Studio")
    st.caption("Private studio session · Enter your pass code to unlock the console.")

    with st.container(border=True):
        with st.form("studio_pass_form"):
            entered = st.text_input(
                "Studio pass code",
                type="password",
                placeholder="Enter your studio pass",
            )
            submitted = st.form_submit_button("Unlock studio", type="primary", width="stretch")

        if submitted:
            if hmac.compare_digest(entered.strip(), required_pass):
                st.session_state["studio_unlocked"] = True
                st.rerun()
            else:
                st.error("Wrong studio pass code. Check your invite message and try again.")
    return False


st.set_page_config(
    page_title="Jet's Sound Rocket Studio",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_init_session_state()

required_pass = _get_secret_or_env("APP_PASSWORD")
if not _render_studio_pass_gate(required_pass):
    st.stop()

gemini_key = resolve_gemini_api_key(_get_secret_or_env("GEMINI_API_KEY"))
gemini_model = resolve_gemini_model()

# ---------------------------------------------------------------------------
# Sidebar — Compact Studio Console Status & Quick Presets
# ---------------------------------------------------------------------------
with st.sidebar:
    st.subheader("🚀 Sound Rocket Console")
    st.caption("Mix genre DNA, flip keywords into bars, and lay vocal takes from phone or laptop.")

    with st.container(border=True):
        st.markdown("**Session DNA**")
        drum_choice = st.selectbox(
            "Drum DNA",
            list(DRUM_PRESETS.keys()),
            index=list(DRUM_PRESETS.keys()).index(st.session_state["drum_dna"]),
            help="Drums and groove pocket loaded into Beat Lab and the Vocal Booth backing deck.",
        )
        if drum_choice != st.session_state["drum_dna"]:
            st.session_state["drum_dna"] = drum_choice
            st.session_state["studio_bpm"] = int(DRUM_PRESETS[drum_choice]["bpm"])

        melody_choice = st.selectbox(
            "Melody / Bass DNA",
            list(MELODY_PRESETS.keys()),
            index=list(MELODY_PRESETS.keys()).index(st.session_state["melody_dna"]),
            help="Swap chords and 808 glides independently from your drums.",
        )
        st.session_state["melody_dna"] = melody_choice

        key_choice = st.selectbox(
            "Key",
            list(KEY_ROOT_MIDI.keys()),
            index=list(KEY_ROOT_MIDI.keys()).index(st.session_state["studio_key"]),
        )
        st.session_state["studio_key"] = key_choice

        bpm_val = st.slider(
            "Session BPM",
            min_value=65,
            max_value=165,
            value=int(st.session_state["studio_bpm"]),
            help="Syncs Beat Lab tempo, teleprompter pace, and Vocal Booth slap delay.",
        )
        st.session_state["studio_bpm"] = int(bpm_val)

    verse_lines = [ln for ln in st.session_state["teleprompter_text"].splitlines() if ln.strip()]
    st.metric("Loaded booth bars", f"{len(verse_lines)} lines")
    st.metric("Saved vocal takes", str(len(st.session_state["takes"])))

    if gemini_key:
        st.success(f"Live Gemini AI ready ({gemini_model})")
    else:
        st.info(
            f"Offline studio helper active. Set `GEMINI_API_KEY` for live `{DEFAULT_GEMINI_MODEL}` bars."
        )

    if required_pass:
        if st.button("Lock studio", icon=":material/lock:", width="stretch"):
            st.session_state["studio_unlocked"] = False
            st.rerun()

# ---------------------------------------------------------------------------
# Compact Mobile-Friendly Hero Header
# ---------------------------------------------------------------------------
st.title("🚀 Jet's Sound Rocket Studio")
st.caption(
    f"Active rig: **{st.session_state['drum_dna']}** drums × "
    f"**{st.session_state['melody_dna']}** · **{st.session_state['studio_key']}** · "
    f"**{st.session_state['studio_bpm']} BPM**"
)

tab_beat, tab_bars, tab_booth = st.tabs(
    ["🎛️ Beat Lab", "✍️ Bars & Rhymes", "🎙️ Booth & Zone"]
)

# ===========================================================================
# TAB 1: GENRE-DNA BEAT LAB & TELEPROMPTER
# ===========================================================================
with tab_beat:
    col_a, col_b, col_c = st.columns([2, 2, 1], vertical_alignment="bottom")
    with col_a:
        t1_drum = st.selectbox(
            "Mix drums from",
            list(DRUM_PRESETS.keys()),
            index=list(DRUM_PRESETS.keys()).index(st.session_state["drum_dna"]),
            key="t1_drum_select",
        )
    with col_b:
        t1_melody = st.selectbox(
            "Mix melody / 808 from",
            list(MELODY_PRESETS.keys()),
            index=list(MELODY_PRESETS.keys()).index(st.session_state["melody_dna"]),
            key="t1_melody_select",
        )
    with col_c:
        if st.button("Load combo", type="primary", width="stretch"):
            st.session_state["drum_dna"] = t1_drum
            st.session_state["melody_dna"] = t1_melody
            st.session_state["studio_bpm"] = int(DRUM_PRESETS[t1_drum]["bpm"])
            st.rerun()

    st.caption(
        f"**Drums:** {DRUM_PRESETS[st.session_state['drum_dna']]['description']}  |  "
        f"**Melody:** {MELODY_PRESETS[st.session_state['melody_dna']]['description']}"
    )

    beat_html = beat_studio_html(
        default_drum=st.session_state["drum_dna"],
        default_melody=st.session_state["melody_dna"],
        default_key=st.session_state["studio_key"],
        default_bpm=st.session_state["studio_bpm"],
        teleprompter_text=st.session_state["teleprompter_text"],
        compact=False,
    )
    st.iframe(
        beat_html,
        height=760,
        alt="Genre-DNA Web Audio Beat Mixer, 16-step sequencer, live visualizer, and BPM teleprompter",
    )

# ===========================================================================
# TAB 2: KEYWORD-TO-BARS AI LYRIC CO-WRITER & MULTISYLLABIC RHYME LAB
# ===========================================================================
with tab_bars:
    left_col, right_col = st.columns([1.15, 1.0], gap="large")

    with left_col:
        st.subheader("AI Lyric Co-Writer")
        writer_mode = st.segmented_control(
            "Co-writer mode",
            ["Keywords → 3 Options", "Finish My Bar", "Rhyme Bank"],
            default="Keywords → 3 Options",
            label_visibility="collapsed",
        )

        style_col, mood_col = st.columns(2)
        with style_col:
            lyric_style = st.selectbox("Flow & genre pocket", STYLE_OPTIONS, index=0)
        with mood_col:
            lyric_mood = st.selectbox("Vibe / energy", MOOD_OPTIONS, index=0)

        if writer_mode == "Keywords → 3 Options":
            with st.form("kw_bars_form"):
                raw_kw = st.text_input(
                    "Drop 3–6 keywords (comma-separated)",
                    placeholder="e.g., midnight, rocket, stage, coast, thunder",
                )
                bar_count = st.segmented_control(
                    "Bars per option",
                    [4, 8, 12, 16],
                    default=8,
                )
                go_bars = st.form_submit_button(
                    "Generate 3 bar options",
                    type="primary",
                    width="stretch",
                )
            if go_bars:
                kws = parse_keywords(raw_kw)
                try:
                    with st.spinner("Cooking 3 distinct pockets..."):
                        res = generate_bars(
                            keywords=kws,
                            style=lyric_style,
                            mood=lyric_mood,
                            bar_count=int(bar_count or 8),
                            api_key=gemini_key or None,
                        )
                    st.session_state["ai_output"] = res["text"]
                    st.session_state["ai_mode_label"] = (
                        f"Keywords → Bars ({res['model']})"
                    )
                except Exception as exc:
                    st.error(f"Lyric generator hit a snag: {exc}")

        elif writer_mode == "Finish My Bar":
            with st.form("finish_bar_form"):
                setup_line = st.text_input(
                    "Your setup bar",
                    placeholder="e.g., Stepped under the spotlights with the sub-bass shaking",
                )
                extra_kw = st.text_input(
                    "Optional keywords to hit (comma-separated)",
                    placeholder="e.g., crown, rocket, silence",
                )
                go_finish = st.form_submit_button(
                    "Give me 3 punchlines",
                    type="primary",
                    width="stretch",
                )
            if go_finish:
                if not setup_line.strip():
                    st.warning("Type one setup bar first so the engine can match your syllable pocket.")
                else:
                    try:
                        with st.spinner("Matching syllable count and internal rhymes..."):
                            res = finish_bar(
                                setup_line=setup_line,
                                style=lyric_style,
                                keywords=parse_keywords(extra_kw),
                                api_key=gemini_key or None,
                            )
                        st.session_state["ai_output"] = res["text"]
                        st.session_state["ai_mode_label"] = (
                            f"Finish My Bar ({res['model']})"
                        )
                    except Exception as exc:
                        st.error(f"Finish-bar helper hit a snag: {exc}")

        else:
            with st.form("rhyme_bank_form"):
                rhyme_word = st.text_input(
                    "Word or end-phrase to rhyme",
                    placeholder="e.g., sound rocket, spotlight, symphony, midnight",
                )
                go_rhyme = st.form_submit_button(
                    "Build multisyllabic rhyme bank",
                    type="primary",
                    width="stretch",
                )
            if go_rhyme:
                try:
                    with st.spinner("Pulling perfect, multi-syllable, and slant rhymes..."):
                        res = generate_rhyme_bank(
                            word=rhyme_word or "sound rocket",
                            style=lyric_style,
                            api_key=gemini_key or None,
                        )
                    st.session_state["ai_output"] = res["text"]
                    st.session_state["ai_mode_label"] = f"Rhyme Bank ({res['model']})"
                except Exception as exc:
                    st.error(f"Rhyme bank hit a snag: {exc}")

        if st.session_state["ai_output"]:
            with st.container(border=True):
                st.caption(st.session_state["ai_mode_label"] or "Generated bars")
                st.markdown(st.session_state["ai_output"])

                send_c1, send_c2, send_c3 = st.columns(3)
                with send_c1:
                    if st.button("Load Option 1 → Booth", width="stretch"):
                        st.session_state["teleprompter_text"] = extract_clean_bars(
                            st.session_state["ai_output"], 1
                        )
                        st.toast("Option 1 loaded into the Booth Teleprompter!")
                        st.rerun()
                with send_c2:
                    if st.button("Load Option 2 → Booth", width="stretch"):
                        st.session_state["teleprompter_text"] = extract_clean_bars(
                            st.session_state["ai_output"], 2
                        )
                        st.toast("Option 2 loaded into the Booth Teleprompter!")
                        st.rerun()
                with send_c3:
                    if st.button("Load Option 3 → Booth", width="stretch"):
                        st.session_state["teleprompter_text"] = extract_clean_bars(
                            st.session_state["ai_output"], 3
                        )
                        st.toast("Option 3 loaded into the Booth Teleprompter!")
                        st.rerun()

    with right_col:
        st.subheader("Active Verse Pad & Booth Teleprompter")
        st.caption("Edit your bars here — anything saved here auto-scrolls in Beat Lab and the Vocal Booth.")

        edited_verse = st.text_area(
            "Active verse / hook lines",
            value=st.session_state["teleprompter_text"],
            height=290,
            key="verse_pad_editor",
            label_visibility="collapsed",
        )

        # Live syllable-per-bar cadence preview
        active_lines = [ln.strip() for ln in edited_verse.splitlines() if ln.strip()]
        if active_lines:
            avg_syl = sum(count_syllables_rough(ln) for ln in active_lines) / len(active_lines)
            st.caption(
                f"**{len(active_lines)} bars** loaded · avg **~{avg_syl:.1f} syllables/bar** "
                f"(sweet spot: 10–14 for Boom Bap/Drill, 8–12 for hooks)"
            )

        pad_c1, pad_c2 = st.columns(2)
        with pad_c1:
            if st.button("🚀 Send to Booth Teleprompter", type="primary", width="stretch"):
                st.session_state["teleprompter_text"] = edited_verse.strip() or DEFAULT_TELEPROMPTER
                st.success("Synced to Beat Lab & Vocal Booth teleprompter.")
        with pad_c2:
            st.download_button(
                "Download lyrics (.txt)",
                data=(edited_verse or "").encode("utf-8"),
                file_name="jets_sound_rocket_bars.txt",
                mime="text/plain",
                width="stretch",
            )

# ===========================================================================
# TAB 3: VOCAL BOOTH, TAKE BIN, STUDIO FX RACK & FOCUS ZONE
# ===========================================================================
with tab_booth:
    st.subheader("🎙️ Vocal Booth")
    st.caption(
        "Pop AirPods or headphones on (or flip the iPhone side Silent switch off). "
        "Rehearse with the beat + teleprompter, hit Record to capture clean vocals, then mix your vocal straight over the beat in the FX Rack below."
    )

    booth_beat_html = beat_studio_html(
        default_drum=st.session_state["drum_dna"],
        default_melody=st.session_state["melody_dna"],
        default_key=st.session_state["studio_key"],
        default_bpm=st.session_state["studio_bpm"],
        teleprompter_text=st.session_state["teleprompter_text"],
        compact=True,
    )
    st.iframe(
        booth_beat_html,
        height=445,
        alt="Compact backing beat player and BPM-synced vocal booth teleprompter",
    )

    with st.container(border=True):
        rec_col, label_col = st.columns([2, 1], vertical_alignment="bottom")
        with rec_col:
            recorded_audio = st.audio_input(
                "Record vocal take (44.1 kHz studio WAV)",
                sample_rate=44100,
                key="vocal_mic_input",
                help="Uses your device microphone directly in the browser for clean WAV capture.",
            )
        with label_col:
            custom_take_name = st.text_input(
                "Take label (optional)",
                placeholder=f"Take {len(st.session_state['takes']) + 1}",
                key="take_label_input",
            )

        if recorded_audio is not None:
            raw_wav = recorded_audio.getvalue()
            digest = hashlib.sha256(raw_wav).hexdigest()[:16]
            if raw_wav and digest != st.session_state["last_audio_digest"]:
                take_num = len(st.session_state["takes"]) + 1
                label = custom_take_name.strip() or f"Take {take_num} ({st.session_state['drum_dna']} · {st.session_state['studio_bpm']} BPM)"
                st.session_state["takes"].append(
                    {
                        "label": label,
                        "wav_bytes": raw_wav,
                        "bpm": st.session_state["studio_bpm"],
                        "time": datetime.now().strftime("%H:%M:%S"),
                    }
                )
                st.session_state["selected_take_idx"] = len(st.session_state["takes"]) - 1
                st.session_state["last_audio_digest"] = digest
                st.toast(f"Saved {label} to your Take Bin!")

    # Take Bin & Web Audio Studio FX Player
    takes = st.session_state["takes"]
    if takes:
        st.subheader("Take Bin & Studio FX Rack")
        take_labels = [f"{i + 1}. {t['label']} ({t['time']})" for i, t in enumerate(takes)]
        sel_col, dl_col, clear_col = st.columns([2.2, 1, 0.8], vertical_alignment="bottom")
        with sel_col:
            chosen_idx = st.selectbox(
                "Select take to A/B & mix",
                range(len(takes)),
                index=min(st.session_state["selected_take_idx"], len(takes) - 1),
                format_func=lambda idx: take_labels[idx],
            )
            st.session_state["selected_take_idx"] = chosen_idx

        active_take = takes[chosen_idx]
        safe_fname = f"jet_sound_rocket_take_{chosen_idx + 1}.wav"

        with dl_col:
            st.download_button(
                "Download raw .wav",
                data=active_take["wav_bytes"],
                file_name=safe_fname,
                mime="audio/wav",
                width="stretch",
            )
        with clear_col:
            if st.button("Clear bin", width="stretch"):
                st.session_state["takes"] = []
                st.session_state["selected_take_idx"] = 0
                st.session_state["last_audio_digest"] = ""
                st.rerun()

        fx_html = vocal_fx_player_html(
            wav_b64=encode_audio_b64(active_take["wav_bytes"]),
            take_label=active_take["label"],
            bpm=active_take["bpm"],
            drum_dna=st.session_state["drum_dna"],
            melody_dna=st.session_state["melody_dna"],
            key_name=st.session_state["studio_key"],
        )
        st.iframe(
            fx_html,
            height=330,
            alt="Web Audio Studio Vocal FX Rack with Reverb, Opera Hall, BPM Delay, Clarity EQ, and Beat Mix",
        )
    else:
        st.info(
            "No takes recorded yet. Put on headphones, hit Play on the beat deck above, and press the mic button to save Take 1.",
            title="Take Bin ready",
        )

    st.divider()
    st.subheader("🎧 Studio Lock-In Zone")
    st.caption("Dial in stereo binaural focus tones, warm brown noise, vinyl crackle, and a 15-minute beat-and-bars sprint.")
    st.iframe(
        binaural_zone_html(),
        height=350,
        alt="Stereo Binaural Beats, Warm Brown Noise, Vinyl Crackle, and Studio Sprint Timer",
    )
