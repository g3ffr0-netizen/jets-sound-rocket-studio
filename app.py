"""Jet's Sound Rocket Studio v3 — Studio Kit DSP, Scale-Lock Auto-Tune, Song Vault & Master Bounce."""

from __future__ import annotations

import hashlib
import os
from datetime import datetime
from typing import Any

import streamlit as st

from studio.auth import parse_member_codes, verify_studio_pass
from studio.beat_engine import (
    DRUM_PRESETS,
    KEY_ROOT_MIDI,
    KIT_VOICINGS,
    MELODY_PRESETS,
    beat_studio_html,
)
from studio.focus_zone import binaural_zone_html
from studio.lyric_engine import (
    DEFAULT_GEMINI_MODEL,
    MOOD_OPTIONS,
    SONG_SECTIONS,
    STYLE_OPTIONS,
    analyze_rhyme_scheme,
    count_syllables_rough,
    extract_clean_bars,
    finish_bar,
    format_song_sheet,
    generate_bars,
    generate_rhyme_bank,
    parse_keywords,
    polish_draft,
    resolve_gemini_api_key,
    resolve_gemini_model,
)
from studio.project_vault import (
    build_project_snapshot,
    export_project_json,
    import_project_json,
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
        "studio_member": "",
        "drum_dna": "Aussie / UK Drill",
        "melody_dna": "Dark Operatic Strings",
        "kit_voicing": "Heavy 808 Studio",
        "studio_key": "C Minor",
        "studio_bpm": 142,
        "song_title": "Sound Rocket Session 01",
        "active_section": "Verse 1",
        "song_sections": {
            "Hook": "",
            "Verse 1": DEFAULT_TELEPROMPTER,
            "Verse 2": "",
            "Bridge / Outro": "",
        },
        "album_vault": {},
        "teleprompter_text": DEFAULT_TELEPROMPTER,
        "ai_output": "",
        "ai_mode_label": "",
        "takes": [],
        "selected_take_idx": 0,
        "last_audio_digest": "",
        "custom_beat_b64": "",
        "custom_beat_name": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _apply_project_snapshot(snap: dict[str, Any]) -> None:
    """Load a saved or imported project snapshot into active studio session state."""
    st.session_state["song_title"] = snap["title"]
    st.session_state["drum_dna"] = snap["drum_dna"]
    st.session_state["melody_dna"] = snap["melody_dna"]
    st.session_state["kit_voicing"] = snap["kit_voicing"]
    st.session_state["studio_key"] = snap["key_name"]
    st.session_state["studio_bpm"] = snap["bpm"]
    st.session_state["song_sections"] = dict(snap["sections"])
    preferred = (
        snap["sections"].get("Verse 1")
        or snap["sections"].get("Hook")
        or DEFAULT_TELEPROMPTER
    )
    st.session_state["teleprompter_text"] = preferred


def _render_studio_pass_gate(valid_codes: dict[str, str], stripe_url: str) -> bool:
    """Render studio pass gate when APP_PASSWORD or STUDIO_PASS_CODES is configured."""
    if not valid_codes:
        return True
    if st.session_state.get("studio_unlocked"):
        return True

    st.title("🚀 Jet's Sound Rocket Studio")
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
            res = verify_studio_pass(entered, valid_codes)
            if res["ok"]:
                st.session_state["studio_unlocked"] = True
                st.session_state["studio_member"] = res["member"]
                st.rerun()
            else:
                st.error("Wrong studio pass code. Check your message and try again.")

        if stripe_url:
            st.divider()
            st.link_button("Get a Studio Member Pass", stripe_url, width="stretch")
    return False


st.set_page_config(
    page_title="Jet's Sound Rocket Studio",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_init_session_state()

valid_pass_codes = parse_member_codes(
    single_password=_get_secret_or_env("APP_PASSWORD"),
    member_codes_raw=_get_secret_or_env("STUDIO_PASS_CODES"),
)
stripe_link = _get_secret_or_env("STRIPE_PAYMENT_LINK")

if not _render_studio_pass_gate(valid_pass_codes, stripe_link):
    st.stop()

gemini_key = resolve_gemini_api_key(_get_secret_or_env("GEMINI_API_KEY"))
gemini_model = resolve_gemini_model()

# ---------------------------------------------------------------------------
# Sidebar — Console DNA, Album Vault & Portable Project Save/Load
# ---------------------------------------------------------------------------
with st.sidebar:
    st.subheader("🚀 Sound Rocket Console")
    if st.session_state.get("studio_member"):
        st.caption(f"Signed in as **{st.session_state['studio_member']}**")
    else:
        st.caption("Mix studio kits, flip keywords into bars, Auto-Tune vocals, and bounce master .WAV mixes.")

    with st.container(border=True):
        st.markdown("**Session DNA**")
        drum_choice = st.selectbox(
            "Drum DNA",
            list(DRUM_PRESETS.keys()),
            index=list(DRUM_PRESETS.keys()).index(st.session_state["drum_dna"]),
        )
        if drum_choice != st.session_state["drum_dna"]:
            st.session_state["drum_dna"] = drum_choice
            st.session_state["studio_bpm"] = int(DRUM_PRESETS[drum_choice]["bpm"])
            st.session_state["kit_voicing"] = DRUM_PRESETS[drum_choice].get("kit", "Heavy 808 Studio")

        melody_choice = st.selectbox(
            "Melody / Bass DNA",
            list(MELODY_PRESETS.keys()),
            index=list(MELODY_PRESETS.keys()).index(st.session_state["melody_dna"]),
        )
        st.session_state["melody_dna"] = melody_choice

        kit_choice = st.selectbox(
            "Studio Kit Voicing",
            list(KIT_VOICINGS.keys()),
            index=list(KIT_VOICINGS.keys()).index(st.session_state["kit_voicing"]),
            help=KIT_VOICINGS[st.session_state["kit_voicing"]]["description"],
        )
        st.session_state["kit_voicing"] = kit_choice

        key_choice = st.selectbox(
            "Key (Beat + Auto-Tune)",
            list(KEY_ROOT_MIDI.keys()),
            index=list(KEY_ROOT_MIDI.keys()).index(st.session_state["studio_key"]),
        )
        st.session_state["studio_key"] = key_choice

        bpm_val = st.slider(
            "Session BPM",
            min_value=65,
            max_value=165,
            value=int(st.session_state["studio_bpm"]),
        )
        st.session_state["studio_bpm"] = int(bpm_val)

    # Portable Album Vault (in-session track switching + .rocket.json iPhone Files backup)
    with st.container(border=True):
        st.markdown("**Album Vault & Project Backup**")
        cur_snap = build_project_snapshot(
            title=st.session_state["song_title"],
            drum_dna=st.session_state["drum_dna"],
            melody_dna=st.session_state["melody_dna"],
            kit_voicing=st.session_state["kit_voicing"],
            key_name=st.session_state["studio_key"],
            bpm=st.session_state["studio_bpm"],
            sections=st.session_state["song_sections"],
        )
        if st.button("Save track to Vault", icon=":material/save:", width="stretch"):
            st.session_state["album_vault"][cur_snap["title"]] = cur_snap
            st.toast(f"Saved '{cur_snap['title']}' to Album Vault!")

        vault_titles = list(st.session_state["album_vault"].keys())
        if vault_titles:
            chosen_track = st.selectbox("Load track from Vault", vault_titles)
            if st.button("Open selected track", width="stretch"):
                _apply_project_snapshot(st.session_state["album_vault"][chosen_track])
                st.toast(f"Loaded '{chosen_track}'!")
                st.rerun()

        st.download_button(
            "Save .rocket.json to Files",
            data=export_project_json(cur_snap).encode("utf-8"),
            file_name=f"{cur_snap['title'].lower().replace(' ', '_')}.rocket.json",
            mime="application/json",
            width="stretch",
        )
        up_proj = st.file_uploader(
            "Restore .rocket.json project",
            type=["json"],
            key="restore_rocket_proj",
        )
        if up_proj is not None:
            try:
                loaded_snap = import_project_json(up_proj.getvalue().decode("utf-8"))
                if st.button(f"Load '{loaded_snap['title']}'", type="primary", width="stretch"):
                    st.session_state["album_vault"][loaded_snap["title"]] = loaded_snap
                    _apply_project_snapshot(loaded_snap)
                    st.toast(f"Restored '{loaded_snap['title']}'!")
                    st.rerun()
            except Exception as exc:
                st.error(f"Could not read project file: {exc}")

    verse_lines = [ln for ln in st.session_state["teleprompter_text"].splitlines() if ln.strip()]
    st.metric("Loaded booth bars", f"{len(verse_lines)} lines")
    st.metric("Saved vocal takes", str(len(st.session_state["takes"])))

    if gemini_key:
        st.success(f"Live Gemini AI ready ({gemini_model})")
    else:
        st.info(
            f"Offline studio helper active. Set `GEMINI_API_KEY` for live `{DEFAULT_GEMINI_MODEL}` bars."
        )

    if valid_pass_codes:
        if st.button("Lock studio", icon=":material/lock:", width="stretch"):
            st.session_state["studio_unlocked"] = False
            st.rerun()

# ---------------------------------------------------------------------------
# Compact Mobile-Friendly Hero Header
# ---------------------------------------------------------------------------
st.title("🚀 Jet's Sound Rocket Studio")
st.caption(
    f"Track: **{st.session_state['song_title']}** · "
    f"**{st.session_state['drum_dna']}** × **{st.session_state['melody_dna']}** · "
    f"**{st.session_state['kit_voicing']}** · **{st.session_state['studio_key']}** · "
    f"**{st.session_state['studio_bpm']} BPM**"
)

tab_beat, tab_bars, tab_booth = st.tabs(
    ["🎛️ Beat Lab", "✍️ Bars & Song Builder", "🎙️ Vocal Booth & Zone"]
)

# ===========================================================================
# TAB 1: GENRE-DNA BEAT LAB v3 (3 STUDIO KITS, 808 GRIT, DROP FX & WAV EXPORT)
# ===========================================================================
with tab_beat:
    col_a, col_b, col_k, col_c = st.columns([1.8, 1.8, 1.5, 1], vertical_alignment="bottom")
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
    with col_k:
        t1_kit = st.selectbox(
            "Studio kit voicing",
            list(KIT_VOICINGS.keys()),
            index=list(KIT_VOICINGS.keys()).index(st.session_state["kit_voicing"]),
            key="t1_kit_select",
        )
    with col_c:
        if st.button("Load combo", type="primary", width="stretch"):
            st.session_state["drum_dna"] = t1_drum
            st.session_state["melody_dna"] = t1_melody
            st.session_state["kit_voicing"] = t1_kit
            st.session_state["studio_bpm"] = int(DRUM_PRESETS[t1_drum]["bpm"])
            st.rerun()

    st.caption(
        f"**Kit:** {KIT_VOICINGS[st.session_state['kit_voicing']]['description']}  |  "
        f"**Melody:** {MELODY_PRESETS[st.session_state['melody_dna']]['description']}"
    )

    beat_html = beat_studio_html(
        default_drum=st.session_state["drum_dna"],
        default_melody=st.session_state["melody_dna"],
        default_key=st.session_state["studio_key"],
        default_kit=st.session_state["kit_voicing"],
        default_bpm=st.session_state["studio_bpm"],
        teleprompter_text=st.session_state["teleprompter_text"],
        compact=False,
    )
    st.iframe(
        beat_html,
        height=850,
        alt="Genre-DNA Beat Mixer v3 with 3 Studio Kit Voicings, Layered 808/Clap/Hat DSP, Drop FX, 8-Bar WAV Export, and BPM Teleprompter",
    )

# ===========================================================================
# TAB 2: AI LYRIC CO-WRITER, FREESTYLE POLISHER, SONG BUILDER & RHYME RADAR
# ===========================================================================
with tab_bars:
    left_col, right_col = st.columns([1.12, 1.0], gap="large")

    with left_col:
        st.subheader("AI Lyric Co-Writer")
        writer_mode = st.segmented_control(
            "Co-writer mode",
            ["Keywords → 3 Options", "Finish My Bar", "Polish Freestyle", "Rhyme Bank"],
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
                bar_count = st.segmented_control("Bars per option", [4, 8, 12, 16], default=8)
                go_bars = st.form_submit_button("Generate 3 bar options", type="primary", width="stretch")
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
                    st.session_state["ai_mode_label"] = f"Keywords → Bars ({res['model']})"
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
                go_finish = st.form_submit_button("Give me 3 punchlines", type="primary", width="stretch")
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
                        st.session_state["ai_mode_label"] = f"Finish My Bar ({res['model']})"
                    except Exception as exc:
                        st.error(f"Finish-bar helper hit a snag: {exc}")

        elif writer_mode == "Polish Freestyle":
            with st.form("polish_draft_form"):
                raw_draft = st.text_area(
                    "Paste rough iPhone notes or voice-to-text freestyle",
                    height=130,
                    placeholder="Paste messy rough lines here — keeps your story and voice while tightening cadence and rhymes.",
                )
                go_polish = st.form_submit_button("Tighten cadence & rhymes", type="primary", width="stretch")
            if go_polish:
                if not raw_draft.strip():
                    st.warning("Paste a few rough lines first to polish.")
                else:
                    try:
                        with st.spinner("Tightening flow while keeping your exact voice..."):
                            res = polish_draft(
                                draft_text=raw_draft,
                                style=lyric_style,
                                mood=lyric_mood,
                                api_key=gemini_key or None,
                            )
                        st.session_state["ai_output"] = res["text"]
                        st.session_state["ai_mode_label"] = f"Polish Freestyle ({res['model']})"
                    except Exception as exc:
                        st.error(f"Freestyle polisher hit a snag: {exc}")

        else:
            with st.form("rhyme_bank_form"):
                rhyme_word = st.text_input(
                    "Word or end-phrase to rhyme",
                    placeholder="e.g., sound rocket, spotlight, symphony, midnight",
                )
                go_rhyme = st.form_submit_button("Build multisyllabic rhyme bank", type="primary", width="stretch")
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
                target_sec = st.session_state["active_section"]
                with send_c1:
                    if st.button(f"Load Opt 1 → {target_sec}", width="stretch"):
                        bars = extract_clean_bars(st.session_state["ai_output"], 1)
                        st.session_state["song_sections"][target_sec] = bars
                        st.session_state["teleprompter_text"] = bars
                        st.toast(f"Option 1 loaded into {target_sec} & Teleprompter!")
                        st.rerun()
                with send_c2:
                    if st.button(f"Load Opt 2 → {target_sec}", width="stretch"):
                        bars = extract_clean_bars(st.session_state["ai_output"], 2)
                        st.session_state["song_sections"][target_sec] = bars
                        st.session_state["teleprompter_text"] = bars
                        st.toast(f"Option 2 loaded into {target_sec} & Teleprompter!")
                        st.rerun()
                with send_c3:
                    if st.button(f"Load Opt 3 → {target_sec}", width="stretch"):
                        bars = extract_clean_bars(st.session_state["ai_output"], 3)
                        st.session_state["song_sections"][target_sec] = bars
                        st.session_state["teleprompter_text"] = bars
                        st.toast(f"Option 3 loaded into {target_sec} & Teleprompter!")
                        st.rerun()

    with right_col:
        st.subheader("Song Builder & Rhyme Radar")
        title_val = st.text_input(
            "Track title",
            value=st.session_state["song_title"],
            key="track_title_input",
        )
        st.session_state["song_title"] = title_val

        sec_choice = st.segmented_control(
            "Song section",
            SONG_SECTIONS,
            default=st.session_state["active_section"],
            label_visibility="collapsed",
        )
        if sec_choice and sec_choice != st.session_state["active_section"]:
            st.session_state["active_section"] = sec_choice
            st.rerun()

        cur_sec = st.session_state["active_section"]
        cur_text = st.session_state["song_sections"].get(cur_sec, "")
        edited_sec = st.text_area(
            f"{cur_sec} bars",
            value=cur_text,
            height=225,
            key=f"section_editor_{cur_sec}",
            placeholder=f"Write or drop AI bars for {cur_sec} here (one bar per line)...",
        )
        st.session_state["song_sections"][cur_sec] = edited_sec

        active_lines = [ln.strip() for ln in edited_sec.splitlines() if ln.strip()]
        if active_lines:
            avg_syl = sum(count_syllables_rough(ln) for ln in active_lines) / len(active_lines)
            st.caption(
                f"**{cur_sec}:** {len(active_lines)} bars · avg **~{avg_syl:.1f} syllables/bar** "
                f"(sweet spot: 10–14 Drill/Boom Bap, 8–12 Hook)"
            )

        pad_c1, pad_c2, pad_c3 = st.columns(3)
        with pad_c1:
            if st.button(f"Send {cur_sec} → Booth", type="primary", width="stretch"):
                st.session_state["teleprompter_text"] = edited_sec.strip() or DEFAULT_TELEPROMPTER
                st.toast(f"{cur_sec} synced to Booth Teleprompter!")
        with pad_c2:
            if st.button("Send Full Song → Booth", width="stretch"):
                full_sheet = format_song_sheet(st.session_state["song_title"], st.session_state["song_sections"])
                st.session_state["teleprompter_text"] = full_sheet
                st.toast("Full song loaded onto Booth Teleprompter!")
        with pad_c3:
            full_sheet_dl = format_song_sheet(st.session_state["song_title"], st.session_state["song_sections"])
            st.download_button(
                "Song sheet (.txt)",
                data=full_sheet_dl.encode("utf-8"),
                file_name="jets_sound_rocket_song_sheet.txt",
                mime="text/plain",
                width="stretch",
            )

        if active_lines:
            with st.expander("Rhyme & Cadence Radar (end-rhyme scheme + syllables)", expanded=False):
                scheme_rows = analyze_rhyme_scheme(edited_sec)
                radar_lines = [
                    f"`[{r['tag']}]` `({r['syllables']:02d} syl)` {r['line']}"
                    for r in scheme_rows
                ]
                st.markdown("  \n".join(radar_lines))

# ===========================================================================
# TAB 3: VOCAL BOOTH v3, SCALE-LOCK AUTO-TUNE, MASTER BOUNCE & STUDIO ZONE
# ===========================================================================
with tab_booth:
    st.subheader("🎙️ Vocal Booth, Auto-Tune & Master Bounce")
    st.caption(
        "Pop AirPods or headphones on (or flick the iPhone side Silent switch off). "
        "Rehearse over the Beat Lab groove or import any .mp3/.wav beat, record clean vocals, "
        "switch on **Scale-Lock Auto-Tune + Opera Hall Reverb + Stereo Doubler**, and bounce a finished **Master Mix (.WAV)**."
    )

    beat_mode = st.segmented_control(
        "Backing beat source",
        ["Active Beat Lab Groove", "Upload Custom Beat (.mp3 / .wav)"],
        default="Active Beat Lab Groove",
        label_visibility="collapsed",
    )

    if beat_mode == "Upload Custom Beat (.mp3 / .wav)":
        with st.container(border=True):
            up_beat = st.file_uploader(
                "Drop any producer beat from your iPhone Files or laptop",
                type=["mp3", "wav", "m4a", "ogg"],
                help="Decoded locally in your browser so you can mix your Auto-Tuned FX vocal over your own beat and bounce the master .WAV.",
            )
            if up_beat is not None:
                beat_bytes = up_beat.getvalue()
                st.session_state["custom_beat_b64"] = encode_audio_b64(beat_bytes)
                st.session_state["custom_beat_name"] = up_beat.name
                st.audio(beat_bytes)
                st.success(f"Loaded custom beat: **{up_beat.name}** — wired into Auto-Tune FX Rack & Master Bounce below.")
            elif st.session_state["custom_beat_name"]:
                st.info(f"Active custom beat: **{st.session_state['custom_beat_name']}**")
                if st.button("Clear custom beat"):
                    st.session_state["custom_beat_b64"] = ""
                    st.session_state["custom_beat_name"] = ""
                    st.rerun()
    else:
        booth_beat_html = beat_studio_html(
            default_drum=st.session_state["drum_dna"],
            default_melody=st.session_state["melody_dna"],
            default_key=st.session_state["studio_key"],
            default_kit=st.session_state["kit_voicing"],
            default_bpm=st.session_state["studio_bpm"],
            teleprompter_text=st.session_state["teleprompter_text"],
            compact=True,
        )
        st.iframe(
            booth_beat_html,
            height=465,
            alt="Compact backing beat player and BPM-synced vocal booth teleprompter",
        )

    with st.container(border=True):
        rec_col, label_col = st.columns([2, 1], vertical_alignment="bottom")
        with rec_col:
            recorded_audio = st.audio_input(
                "Record vocal take (44.1 kHz studio WAV)",
                sample_rate=44100,
                key="vocal_mic_input",
                help="Uses your iPhone or desktop microphone directly over HTTPS for clean 44.1 kHz WAV capture.",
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
                label = custom_take_name.strip() or (
                    f"Take {take_num} ({st.session_state['drum_dna']} · {st.session_state['studio_bpm']} BPM)"
                )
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

    takes = st.session_state["takes"]
    if takes:
        st.subheader("Take Bin, Scale-Lock Auto-Tune & Master Bounce")
        take_labels = [f"{i + 1}. {t['label']} ({t['time']})" for i, t in enumerate(takes)]
        sel_col, dl_col, clear_col = st.columns([2.2, 1, 0.8], vertical_alignment="bottom")
        with sel_col:
            chosen_idx = st.selectbox(
                "Select take to Auto-Tune, mix & bounce",
                range(len(takes)),
                index=min(st.session_state["selected_take_idx"], len(takes) - 1),
                format_func=lambda idx: take_labels[idx],
            )
            st.session_state["selected_take_idx"] = chosen_idx

        active_take = takes[chosen_idx]
        safe_fname = f"jet_sound_rocket_take_{chosen_idx + 1}_raw.wav"

        with dl_col:
            st.download_button(
                "Raw vocal (.wav)",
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

        use_custom = beat_mode == "Upload Custom Beat (.mp3 / .wav)" and bool(st.session_state["custom_beat_b64"])
        fx_html = vocal_fx_player_html(
            wav_b64=encode_audio_b64(active_take["wav_bytes"]),
            take_label=active_take["label"],
            bpm=active_take["bpm"],
            drum_dna=st.session_state["drum_dna"],
            melody_dna=st.session_state["melody_dna"],
            kit_voicing=st.session_state["kit_voicing"],
            key_name=st.session_state["studio_key"],
            custom_beat_b64=st.session_state["custom_beat_b64"] if use_custom else "",
            custom_beat_name=st.session_state["custom_beat_name"] if use_custom else "",
        )
        st.iframe(
            fx_html,
            height=410,
            alt="Pro Vocal FX & Scale-Lock Auto-Tune Rack with Opera Hall Reverb, Stereo Doubler, Pocket Nudge, and 1-Click Master Mix WAV Bounce",
        )
    else:
        st.info(
            "No takes recorded yet. Put on AirPods/headphones, rehearse with the beat deck above, and press the mic button to save Take 1.",
            title="Take Bin, Auto-Tune & Master Bounce ready",
        )

    st.divider()
    st.subheader("🎧 Studio Lock-In Zone & Freestyle Drill")
    st.caption(
        "Stereo binaural focus tones, warm brown noise, vinyl crackle, Freestyle Word Flash warm-up, and a 15-minute sprint timer."
    )
    st.iframe(
        binaural_zone_html(),
        height=375,
        alt="Stereo Binaural Beats, Warm Brown Noise, Freestyle Word Flash Drill, and Studio Sprint Timer",
    )
