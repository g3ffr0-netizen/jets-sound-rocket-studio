"""Jet's Sound Rocket Studio v3.5 — iPhone-First Beat Lab, Auto-Tune Vocal Booth, Master Bounce & Rocket Pro."""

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
from studio.billing import (
    FREE_DRUM_PRESETS,
    FREE_KIT_VOICINGS,
    FREE_MELODY_PRESETS,
    FREE_VAULT_LIMIT,
    RocketBillingConfig,
    check_active_subscription_by_email,
    create_billing_portal_session,
    load_rocket_billing_config,
    verify_vip_code,
)
from studio.focus_zone import binaural_zone_html
from studio.looper import (
    LOOP_BAR_OPTIONS,
    LOOP_TRACK_NAMES,
    looper_deck_html,
    trim_and_quantize_wav_loop,
)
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
from studio.vocal_booth import encode_audio_b64, inspect_vocal_bytes, vocal_fx_player_html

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


def _query_param_str(name: str) -> str:
    raw = st.query_params.get(name)
    if isinstance(raw, list):
        return str(raw[0] or "").strip() if raw else ""
    return str(raw or "").strip()


def _init_session_state() -> None:
    defaults: dict[str, Any] = {
        "studio_unlocked": False,
        "studio_member": "",
        "is_rocket_pro": False,
        "pro_member_email": "",
        "pro_customer_id": "",
        "live_portal_url": "",
        "checkout_success_banner": False,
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
        "loop_bars": 2,
        "loop_tracks": [
            {"name": name, "audio_bytes": b"", "clip_label": ""}
            for name in LOOP_TRACK_NAMES
        ],
        "last_loop_digest": "",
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


def _unlock_rocket_pro(raw_input: str, cfg: RocketBillingConfig) -> tuple[bool, str]:
    """Verify Jet's Studio Owner VIP code or an active/trialing Stripe Rocket Pro subscription."""
    candidate = (raw_input or "").strip()
    if verify_vip_code(candidate, cfg.vip_codes):
        st.session_state["is_rocket_pro"] = True
        st.session_state["pro_member_email"] = "Studio Owner / VIP"
        st.session_state["pro_customer_id"] = ""
        st.session_state["checkout_success_banner"] = False
        return True, "Rocket Pro VIP unlocked!"

    if not cfg.stripe_secret_key:
        return False, "Stripe verification key is not configured yet."

    sub = check_active_subscription_by_email(candidate, cfg.stripe_secret_key)
    if not sub["active"]:
        return False, "No active or trialing Rocket Pro subscription found for that email."

    st.session_state["is_rocket_pro"] = True
    st.session_state["pro_member_email"] = sub["email"]
    st.session_state["pro_customer_id"] = sub.get("customer_id", "")
    st.session_state["checkout_success_banner"] = False
    return True, "Rocket Pro unlocked!"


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
                # Unlocking via Studio Owner / Member Pass automatically grants Rocket Pro
                st.session_state["is_rocket_pro"] = True
                st.session_state["pro_member_email"] = res["member"]
                st.rerun()
            else:
                st.error("Wrong studio pass code. Check your message and try again.")

        if stripe_url:
            st.divider()
            st.link_button("Get Rocket Pro — A$5.99/mo", stripe_url, width="stretch")
    return False


st.set_page_config(
    page_title="Jet's Sound Rocket Studio",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_init_session_state()

try:
    billing_cfg = load_rocket_billing_config(st.secrets)
except Exception:
    billing_cfg = load_rocket_billing_config(None)

valid_pass_codes = parse_member_codes(
    single_password=_get_secret_or_env("APP_PASSWORD"),
    member_codes_raw=_get_secret_or_env("STUDIO_PASS_CODES"),
)
stripe_link = billing_cfg.monthly_link or _get_secret_or_env("STRIPE_PAYMENT_LINK")

# Only require the private front-door pass gate if APP_PASSWORD/STUDIO_PASS_CODES is set AND billing isn't public freemium
if valid_pass_codes and not billing_cfg.enabled:
    if not _render_studio_pass_gate(valid_pass_codes, stripe_link):
        st.stop()

if billing_cfg.enabled and _query_param_str("checkout").lower() == "success":
    st.session_state["checkout_success_banner"] = True
    try:
        del st.query_params["checkout"]
    except Exception:
        pass

# Full access when billing is disabled (Jet's private mode) OR user has active Rocket Pro / VIP
is_pro = (not billing_cfg.enabled) or bool(st.session_state.get("is_rocket_pro", False))

available_drums = list(DRUM_PRESETS.keys()) if is_pro else [k for k in FREE_DRUM_PRESETS if k in DRUM_PRESETS]
available_melodies = list(MELODY_PRESETS.keys()) if is_pro else [k for k in FREE_MELODY_PRESETS if k in MELODY_PRESETS]
available_kits = list(KIT_VOICINGS.keys()) if is_pro else [k for k in FREE_KIT_VOICINGS if k in KIT_VOICINGS]

if st.session_state["drum_dna"] not in available_drums:
    st.session_state["drum_dna"] = available_drums[0]
if st.session_state["melody_dna"] not in available_melodies:
    st.session_state["melody_dna"] = available_melodies[0]
if st.session_state["kit_voicing"] not in available_kits:
    st.session_state["kit_voicing"] = available_kits[0]

gemini_key = resolve_gemini_api_key(_get_secret_or_env("GEMINI_API_KEY"))
gemini_model = resolve_gemini_model()

# ---------------------------------------------------------------------------
# Sidebar — Console Defaults, Rocket Pro Membership & Album Vault
# ---------------------------------------------------------------------------
with st.sidebar:
    st.subheader("🚀 Sound Rocket Console")
    if st.session_state.get("studio_member"):
        st.caption(f"Signed in as **{st.session_state['studio_member']}**")
    else:
        st.caption("iPhone-ready beat lab, AI bars, Auto-Tune vocal booth & Master .WAV bounce.")

    # Rocket Pro Membership & Live Stripe Billing Portal (shown when Stripe billing is enabled)
    if billing_cfg.enabled:
        with st.container(border=True):
            if is_pro:
                who = st.session_state.get("pro_member_email") or "Rocket Pro"
                tag = " · Sandbox" if billing_cfg.is_sandbox else ""
                st.success(f"Signed in: **{who}**", title=f"Rocket Pro Active{tag}")
                cust_id = str(st.session_state.get("pro_customer_id") or "").strip()
                if cust_id and billing_cfg.stripe_secret_key:
                    if st.button("Manage / Cancel Subscription", width="stretch", key="btn_rocket_portal"):
                        try:
                            pres = create_billing_portal_session(
                                customer_id=cust_id,
                                return_url=billing_cfg.app_url,
                                secret_key=billing_cfg.stripe_secret_key,
                            )
                            if pres["ok"]:
                                st.session_state["live_portal_url"] = pres["url"]
                            else:
                                st.warning(pres.get("reason") or "Could not open Billing Portal.")
                        except Exception as exc:
                            st.error(f"Billing Portal error: {exc}")
                    if st.session_state.get("live_portal_url"):
                        st.link_button(
                            "Open Stripe Billing Portal",
                            st.session_state["live_portal_url"],
                            type="primary",
                            width="stretch",
                        )
                elif billing_cfg.portal_url:
                    st.link_button("Manage / Cancel Subscription", billing_cfg.portal_url, width="stretch")

                if st.button("Sign out", width="stretch", key="btn_rocket_signout"):
                    st.session_state["is_rocket_pro"] = False
                    st.session_state["pro_member_email"] = ""
                    st.session_state["pro_customer_id"] = ""
                    st.session_state["live_portal_url"] = ""
                    st.rerun()
            else:
                st.markdown("**Free Plan**")
                st.caption(
                    "Includes 3 starter Beat DNAs, 15s live Auto-Tune preview, Word Flash & Sprint Timer. "
                    "Upgrade for full-track Auto-Tune, Master .WAV bounce, all 7 Beat DNAs & unlimited Vault."
                )
                if billing_cfg.monthly_link:
                    st.link_button(
                        "Upgrade to Rocket Pro — A$5.99/mo",
                        billing_cfg.monthly_link,
                        type="primary",
                        width="stretch",
                    )
                with st.expander(
                    "Already Rocket Pro / VIP? Sign In",
                    expanded=bool(st.session_state.get("checkout_success_banner")),
                ):
                    with st.form("rocket_pro_signin_form"):
                        cred_in = st.text_input(
                            "Member email or VIP pass",
                            placeholder="you@example.com or studio pass",
                            key="rocket_signin_input",
                        )
                        go_signin = st.form_submit_button("Verify membership", width="stretch")
                    if go_signin:
                        try:
                            ok, msg = _unlock_rocket_pro(cred_in, billing_cfg)
                            if ok:
                                st.toast(msg)
                                st.rerun()
                            else:
                                st.error(msg)
                        except Exception as exc:
                            st.error(f"Could not verify subscription: {exc}")

    with st.container(border=True):
        st.markdown("**Default Booth DNA**")
        drum_choice = st.selectbox(
            "Drum DNA",
            available_drums,
            index=available_drums.index(st.session_state["drum_dna"]),
            help="Sets the starting drum rhythm and tempo (e.g., Drill, Trap, Country-Trap, Boom Bap) for Beat Lab and the Vocal Booth.",
        )
        if drum_choice != st.session_state["drum_dna"]:
            st.session_state["drum_dna"] = drum_choice
            st.session_state["studio_bpm"] = int(DRUM_PRESETS[drum_choice]["bpm"])
            preferred_kit = DRUM_PRESETS[drum_choice].get("kit", "Heavy 808 Studio")
            st.session_state["kit_voicing"] = preferred_kit if preferred_kit in available_kits else available_kits[0]

        melody_choice = st.selectbox(
            "Melody / Bass DNA",
            available_melodies,
            index=available_melodies.index(st.session_state["melody_dna"]),
            help="Picks the main instrument and 808 bassline (Operatic Strings, Country Banjo, Moody Piano, G-Funk Whistle) independently from your drums.",
        )
        st.session_state["melody_dna"] = melody_choice

        kit_choice = st.selectbox(
            "Studio Kit Voicing",
            available_kits,
            index=available_kits.index(st.session_state["kit_voicing"]),
            help=KIT_VOICINGS[st.session_state["kit_voicing"]]["description"],
        )
        st.session_state["kit_voicing"] = kit_choice

        key_choice = st.selectbox(
            "Key (Beat + Auto-Tune)",
            list(KEY_ROOT_MIDI.keys()),
            index=list(KEY_ROOT_MIDI.keys()).index(st.session_state["studio_key"]),
            help="Locks BOTH your beat's chords/808 AND the Vocal Booth Auto-Tune to the exact same musical scale so your voice always stays in tune with the beat.",
        )
        st.session_state["studio_key"] = key_choice

        bpm_val = st.slider(
            "Session BPM",
            min_value=65,
            max_value=165,
            value=int(st.session_state["studio_bpm"]),
            help="Speed of your song in Beats Per Minute. 78–95 BPM = chill, boom bap, or country-rap; 135–145 BPM = fast drill, grime, and trap.",
        )
        st.session_state["studio_bpm"] = int(bpm_val)

    # Album Vault (1 track on Free; unlimited on Rocket Pro)
    with st.container(border=True):
        st.markdown("**Album Vault & Track Backup**")
        cur_snap = build_project_snapshot(
            title=st.session_state["song_title"],
            drum_dna=st.session_state["drum_dna"],
            melody_dna=st.session_state["melody_dna"],
            kit_voicing=st.session_state["kit_voicing"],
            key_name=st.session_state["studio_key"],
            bpm=st.session_state["studio_bpm"],
            sections=st.session_state["song_sections"],
        )
        vault_dict = st.session_state["album_vault"]
        vault_capped = (not is_pro) and (cur_snap["title"] not in vault_dict) and (len(vault_dict) >= FREE_VAULT_LIMIT)
        if st.button(
            "Save track to Vault",
            icon=":material/save:",
            width="stretch",
            help="Saves your current track title, beat settings, and all 4 lyric sections in this session so you can work on multiple songs.",
        ):
            if vault_capped:
                st.warning("Free plan holds 1 saved track. Upgrade to Rocket Pro (A$5.99/mo) for unlimited Album Vault saves.")
            else:
                st.session_state["album_vault"][cur_snap["title"]] = cur_snap
                st.toast(f"Saved '{cur_snap['title']}' to Album Vault!")

        vault_titles = list(st.session_state["album_vault"].keys())
        if vault_titles:
            chosen_track = st.selectbox("Load track from Vault", vault_titles)
            if st.button("Open selected track", width="stretch"):
                _apply_project_snapshot(st.session_state["album_vault"][chosen_track])
                st.toast(f"Loaded '{chosen_track}'!")
                st.rerun()

        if is_pro:
            st.download_button(
                "Save track file (.rocket.json)",
                data=export_project_json(cur_snap).encode("utf-8"),
                file_name=f"{cur_snap['title'].lower().replace(' ', '_')}.rocket.json",
                mime="application/json",
                width="stretch",
                help="Downloads a tiny backup file to your phone/PC so you can reload your exact song lyrics and beat settings next week.",
            )
            up_proj = st.file_uploader(
                "Restore track file (.json)",
                type=["json"],
                key="restore_rocket_proj",
                help="Upload a previously saved .rocket.json track file to restore your song and beat setup.",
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
                    st.error(f"Could not read track file: {exc}")
        else:
            st.caption("Unlimited Vault saves & `.rocket.json` backups unlock with Rocket Pro.")

    verse_lines = [ln for ln in st.session_state["teleprompter_text"].splitlines() if ln.strip()]
    st.metric("Loaded booth bars", f"{len(verse_lines)} lines")
    st.metric("Saved vocal takes", str(len(st.session_state["takes"])))

    if gemini_key:
        st.success(f"Live Gemini AI ready ({gemini_model})")
    else:
        st.info(f"Offline studio helper active. Set `GEMINI_API_KEY` for live `{DEFAULT_GEMINI_MODEL}` bars.")

    if valid_pass_codes and not billing_cfg.enabled:
        if st.button("Lock studio", icon=":material/lock:", width="stretch"):
            st.session_state["studio_unlocked"] = False
            st.rerun()

# ---------------------------------------------------------------------------
# Compact Mobile-Friendly Hero Header + ?checkout=success Welcome Banner
# ---------------------------------------------------------------------------
st.title("🚀 Jet's Sound Rocket Studio")
tier_badge = "Rocket Pro" if (billing_cfg.enabled and is_pro) else ("Free Preview" if billing_cfg.enabled else "Private Studio")
st.caption(
    f"{tier_badge} · **{st.session_state['song_title']}** · "
    f"**{st.session_state['studio_key']}** · **{st.session_state['studio_bpm']} BPM**"
)

with st.expander("📖 How to Make a Full Song in 5 Minutes (Noob-Friendly Guide)", expanded=False):
    st.markdown(
        "Follow these **4 simple steps** across the 3 tabs below to go from zero to a finished `.WAV` song on your phone:\n\n"
        "1. **🎛️ Step 1 — Build Your Beat (Tab 1 · Beat Lab):**\n"
        "   - Pick a **Drum DNA** (e.g., *Aussie / UK Drill* or *Country-Trap / Outlaw*) and a **Melody / Bass DNA** (e.g., *Dark Operatic Strings* or *Country Banjo / Twang*), then tap **Play Beat**.\n"
        "   - Tap any colored square on the **16-Step Sequencer** to turn hits on or off, slide **808 Grit** up so the bass punches on iPhone speakers, and tap **TRIGGER BREAKDOWN** to test dramatic mid-verse drops.\n"
        "   - *(Optional)* Tap **Export 8-Bar Beat (.WAV)** to save just the beat loop.\n\n"
        "2. **✍️ Step 2 — Write Your Bars (Tab 2 · Bars & Song Builder):**\n"
        "   - Type 3–6 words into **AI Lyric Co-Writer** (or paste rough notes into **Polish Freestyle**) and hit **Generate 3 bar options**.\n"
        "   - Click **Load Opt 1 → Verse 1** (or edit the words yourself on the right), then hit **Send Verse 1 → Booth** so your words auto-scroll on screen when you record.\n\n"
        "3. **🎙️ Step 3 — Record Your Voice (Tab 3 · Vocal Booth & Zone):**\n"
        "   - **Pop AirPods or headphones on** (so the beat doesn't leak into your microphone — and on iPhone make sure the side Silent switch isn't orange if using speakers).\n"
        "   - Use the **Compact Beat + Teleprompter** at the top to rehearse your flow, then press the **Red Mic Button** to record **Take 1** (or import an iPhone Voice Memo).\n\n"
        "4. **🔥 Step 4 — Combine Beat + Voice & Download Your Song (Bottom of Tab 3):**\n"
        "   - Once Take 1 is saved, the **Pro Vocal FX + Auto-Tune Rack** opens automatically right underneath.\n"
        "   - Pick your **Auto-Tune** (*Subtle / Melodic / Cher-Travis*), **Voice Enhancer** (*$1k Studio Mic / Deep Drill / Hook Harmonizer / Vocoder*), **Studio Space** (*Opera Hall / Studio Plate*), and nudge **AirPods Sync Offset (ms)** if Bluetooth felt slightly late.\n"
        "   - Tap **Play Beat + Vocal** to hear your voice sitting right on top of the beat — then tap **Bounce Master Mix (.WAV)** to combine BOTH into one finished song file saved straight to your phone!\n\n"
        "5. **🔁 Bonus — Live 4-Track Loop Station (Tab 4 · Loop Station):**\n"
        "   - Want to build a beatbox, hummed bassline, hook, and ad-lib stack live like a Boss RC-505 looper pedal? Pick **1, 2, or 4 Bars**, record into **Track 1 → Track 4**, then tap the glowing pads LIVE to mute/unmute layers and bounce a **4-Track Loop Mix (.WAV)**!"
    )
    st.divider()
    st.markdown(
        "**Quick Knob & Button Cheat-Sheet:**  \n"
        "- **BPM (Tempo):** Speed of the song (80–95 = chill/country/boom bap; 140+ = fast drill/trap).  \n"
        "- **808 Grit:** Adds warm distortion so deep bass actually thumps on small phone speakers.  \n"
        "- **Swing Pocket:** Shifts off-beat notes slightly for a human head-nod bounce instead of robotic timing.  \n"
        "- **Hat Rolls:** Automatically adds fast trap/drill hi-hat triplets on beats 2 & 4.  \n"
        "- **AirPods Sync Offset (ms):** Slides your vocal slightly earlier (negative ms) or later (positive ms) to fix Bluetooth lag.  \n"
        "- **Album Vault (Left Sidebar):** Saves your track title, beat settings, and lyrics so you can switch songs or back up a `.rocket.json` file."
    )

if billing_cfg.enabled and (not is_pro) and st.session_state.get("checkout_success_banner"):
    with st.container(border=True):
        st.success(
            "Thanks for upgrading to **Jet's Sound Rocket Pro**! Enter your checkout email below to unlock full-track Auto-Tune, Master .WAV bounce, and all 7 Beat DNAs right away.",
            title="Welcome to Rocket Pro",
        )
        with st.form("rocket_welcome_unlock_form"):
            w1, w2 = st.columns([2.4, 1.2], vertical_alignment="bottom")
            w_email = w1.text_input("Checkout email", placeholder="you@example.com", key="rocket_welcome_email")
            w_go = w2.form_submit_button("Unlock Rocket Pro", type="primary", width="stretch")
        if w_go:
            try:
                ok, msg = _unlock_rocket_pro(w_email, billing_cfg)
                if ok:
                    st.toast(msg)
                    st.rerun()
                else:
                    st.error(msg)
            except Exception as exc:
                st.error(f"Could not verify subscription: {exc}")

tab_beat, tab_bars, tab_booth, tab_looper = st.tabs(
    ["🎛️ Beat Lab", "✍️ Bars & Song Builder", "🎙️ Vocal Booth & Zone", "🔁 Loop Station"]
)

# ===========================================================================
# TAB 1: BEAT LAB (CLEAN SINGLE-SOURCE DNA CONTROLS + AUTO-FIT MOBILE HEIGHT)
# ===========================================================================
with tab_beat:
    st.caption(
        "**Step 1 of 4:** Pick your Drums, Melody & Studio Kit below, hit **Play Beat**, tap squares to customize the groove, then head to **✍️ Bars & Song Builder**."
    )
    if billing_cfg.enabled and not is_pro:
        u1, u2 = st.columns([2.6, 1.2], vertical_alignment="center")
        u1.caption(
            "Free tier includes 3 starter Beat DNAs + live Drop FX. Unlock all 7 Beat DNAs, 3 Studio Kits & 8-Bar `.WAV` export with **Rocket Pro (A$5.99/mo)**."
        )
        if billing_cfg.monthly_link:
            u2.link_button("Upgrade — A$5.99/mo", billing_cfg.monthly_link, type="primary", width="stretch")

    beat_html = beat_studio_html(
        default_drum=st.session_state["drum_dna"],
        default_melody=st.session_state["melody_dna"],
        default_key=st.session_state["studio_key"],
        default_kit=st.session_state["kit_voicing"],
        default_bpm=st.session_state["studio_bpm"],
        teleprompter_text=st.session_state["teleprompter_text"],
        compact=False,
        is_pro=is_pro,
    )
    st.iframe(
        beat_html,
        height="content",
        alt="Genre-DNA Beat Mixer with Studio Kit Voicings, 808 Grit, Drop FX, 16-step sequencer, and BPM Teleprompter",
    )

# ===========================================================================
# TAB 2: AI LYRIC CO-WRITER, FREESTYLE POLISHER, SONG BUILDER & RHYME RADAR
# ===========================================================================
with tab_bars:
    st.caption(
        "**Step 2 of 4:** Turn 3–6 keywords (or rough notes) into bars on the left, organize your Hook & Verses on the right, then tap **Send → Booth** before moving to **🎙️ Vocal Booth & Zone**."
    )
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
            lyric_style = st.selectbox(
                "Flow & genre pocket",
                STYLE_OPTIONS,
                index=0,
                help="Controls the rhyme cadence and slang pocket the AI writes in (e.g., Drill, Country-Rap, Boom Bap, Opera-Rap).",
            )
        with mood_col:
            lyric_mood = st.selectbox(
                "Vibe / energy",
                MOOD_OPTIONS,
                index=0,
                help="Sets the emotional tone of the bars (Confident, Dark, Reflective, Hype, or Raw).",
            )

        if writer_mode == "Keywords → 3 Options":
            with st.form("kw_bars_form"):
                raw_kw = st.text_input(
                    "Drop 3–6 keywords (comma-separated)",
                    placeholder="e.g., midnight, rocket, stage, coast, thunder",
                    help="Type any 3 to 6 words or themes separated by commas — the AI weaves them into 3 different rap pockets.",
                )
                bar_count = st.segmented_control(
                    "Bars per option",
                    [4, 8, 12, 16],
                    default=8,
                    help="4 bars = quick hook/punchline, 8 bars = half verse, 16 bars = full classic rap verse.",
                )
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
            help="Name your song — used when saving to the Album Vault or downloading your lyric sheet.",
        )
        st.session_state["song_title"] = title_val

        sec_choice = st.segmented_control(
            "Song section",
            SONG_SECTIONS,
            default=st.session_state["active_section"],
            label_visibility="collapsed",
            help="Switch between Hook, Verse 1, Verse 2, and Bridge/Outro to build a complete song structure.",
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
            if st.button(
                f"Send {cur_sec} → Booth",
                type="primary",
                width="stretch",
                help="Copies just this section onto the scrolling BPM Teleprompter in Beat Lab and the Vocal Booth.",
            ):
                st.session_state["teleprompter_text"] = edited_sec.strip() or DEFAULT_TELEPROMPTER
                st.toast(f"{cur_sec} synced to Booth Teleprompter!")
        with pad_c2:
            if st.button(
                "Send Full Song → Booth",
                width="stretch",
                help="Combines Hook + Verse 1 + Verse 2 + Bridge/Outro together onto the Vocal Booth Teleprompter.",
            ):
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
                help="Downloads your complete formatted lyric sheet as a plain text file.",
            )

        if active_lines:
            with st.expander("Rhyme & Cadence Radar (end-rhyme scheme + syllables)", expanded=False):
                scheme_rows = analyze_rhyme_scheme(edited_sec)
                radar_lines = [f"`[{r['tag']}]` `({r['syllables']:02d} syl)` {r['line']}" for r in scheme_rows]
                st.markdown("  \n".join(radar_lines))

# ===========================================================================
# TAB 3: IPHONE VOCAL BOOTH, SCALE-LOCK AUTO-TUNE, MASTER BOUNCE & LOCK-IN ZONE
# ===========================================================================
with tab_booth:
    st.subheader("🎙️ Vocal Booth, Auto-Tune & Master Bounce")
    st.caption(
        "Pop AirPods or headphones on (or flip the iPhone side Silent switch off). "
        "Record straight on iPhone or drop an iPhone Voice Memo (.m4a/.mp4/.wav), nudge AirPods Sync Offset, "
        "dial in Auto-Tune + Opera Hall Reverb, and bounce a finished **Master Mix (.WAV)**."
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
                help="Decoded locally in your browser so you can mix your Auto-Tuned vocal over your own beat.",
            )
            if up_beat is not None:
                beat_bytes = up_beat.getvalue()
                st.session_state["custom_beat_b64"] = encode_audio_b64(beat_bytes)
                st.session_state["custom_beat_name"] = up_beat.name
                st.audio(beat_bytes)
                st.success(f"Loaded custom beat: **{up_beat.name}** — wired into Auto-Tune FX Rack & Master Bounce.")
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
            is_pro=is_pro,
        )
        st.iframe(
            booth_beat_html,
            height="content",
            alt="Compact backing beat player and BPM-synced vocal booth teleprompter",
        )

    with st.container(border=True):
        rec_col, label_col = st.columns([2, 1], vertical_alignment="bottom")
        with rec_col:
            recorded_audio = st.audio_input(
                "Record vocal take (iPhone / Desktop 44.1 kHz WAV)",
                sample_rate=44100,
                key="vocal_mic_input",
                help="Uses your iPhone or desktop mic directly over HTTPS.",
            )
        with label_col:
            custom_take_name = st.text_input(
                "Take label (optional)",
                placeholder=f"Take {len(st.session_state['takes']) + 1}",
                key="take_label_input",
                help="Give this recording a name (e.g., 'Hook Take 1' or 'Verse Aggressive') so it's easy to find in your Take Bin.",
            )

        imported_vocal = st.file_uploader(
            "Or import an iPhone Voice Memo / browser vocal clip (.m4a, .mp4, .aac, .wav, .webm)",
            type=["m4a", "mp4", "aac", "wav", "webm"],
            key="vocal_file_import",
            help="Already recorded a vocal in Apple Voice Memos? Drop it here to add Auto-Tune, Voice Changers, Reverb & mix it over your beat.",
        )

        incoming_bytes: bytes | None = None
        incoming_name = ""
        if recorded_audio is not None:
            incoming_bytes = recorded_audio.getvalue()
            incoming_name = "mic_take.wav"
        elif imported_vocal is not None:
            incoming_bytes = imported_vocal.getvalue()
            incoming_name = imported_vocal.name

        if incoming_bytes:
            digest = hashlib.sha256(incoming_bytes).hexdigest()[:16]
            if digest != st.session_state["last_audio_digest"]:
                check = inspect_vocal_bytes(incoming_bytes, incoming_name)
                if not check["ok"]:
                    st.warning(check["reason"])
                else:
                    take_num = len(st.session_state["takes"]) + 1
                    label = custom_take_name.strip() or (
                        f"Take {take_num} ({st.session_state['drum_dna']} · {st.session_state['studio_bpm']} BPM)"
                    )
                    st.session_state["takes"].append(
                        {
                            "label": label,
                            "wav_bytes": incoming_bytes,
                            "format": check["format"],
                            "bpm": st.session_state["studio_bpm"],
                            "time": datetime.now().strftime("%H:%M:%S"),
                        }
                    )
                    st.session_state["selected_take_idx"] = len(st.session_state["takes"]) - 1
                    st.session_state["last_audio_digest"] = digest
                    st.toast(f"Saved {label} ({check['format']}) to your Take Bin!")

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
                help="Pick any saved take to A/B compare, add Auto-Tune/FX, and bounce into a finished Master Mix (.WAV).",
            )
            st.session_state["selected_take_idx"] = chosen_idx

        active_take = takes[chosen_idx]
        safe_fname = f"jet_sound_rocket_take_{chosen_idx + 1}_raw.wav"

        with dl_col:
            st.download_button(
                "Raw vocal",
                data=active_take["wav_bytes"],
                file_name=safe_fname,
                mime=active_take.get("format") or "audio/wav",
                width="stretch",
                help="Downloads just your dry, unprocessed voice recording (use 'Bounce Master Mix (.WAV)' below to download Beat + FX Voice combined!).",
            )
        with clear_col:
            if st.button(
                "Clear bin",
                width="stretch",
                help="Clears all recorded takes from this session to start fresh.",
            ):
                st.session_state["takes"] = []
                st.session_state["selected_take_idx"] = 0
                st.session_state["last_audio_digest"] = ""
                st.rerun()

        if billing_cfg.enabled and not is_pro and billing_cfg.monthly_link:
            st.info(
                "Free preview includes **15s live Auto-Tune**. Upgrade to **Rocket Pro (A$5.99/mo)** for full-track Auto-Tune and 1-click **Master Mix (.WAV)** export.",
                title="Rocket Pro Export",
            )
            st.link_button("Unlock Rocket Pro — A$5.99/mo (Apple Pay / Card)", billing_cfg.monthly_link, type="primary", width="stretch")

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
            is_pro=is_pro,
        )
        st.iframe(
            fx_html,
            height="content",
            alt="Pro Vocal FX & Scale-Lock Auto-Tune Rack with AirPods Sync Offset and 1-Click Master Mix WAV Bounce",
        )
    else:
        st.info(
            "No takes recorded yet. Put on AirPods/headphones, rehearse with the beat deck above, and press the mic button (or upload a Voice Memo) to save Take 1.",
            title="Take Bin, Auto-Tune & Master Bounce ready",
        )

    st.divider()
    st.subheader("🎧 Studio Lock-In Zone & Freestyle Drill")
    st.caption(
        "Stereo binaural focus tones, warm brown noise, vinyl crackle, 4s Freestyle Word Flash warm-up, and a 15-minute sprint timer."
    )
    st.iframe(
        binaural_zone_html(),
        height="content",
        alt="Stereo Binaural Beats, Warm Brown Noise, Sound Rocket 4s Freestyle Word Flash, and Studio Sprint Timer",
    )

# ===========================================================================
# TAB 4: 4-TRACK LIVE LOOP STATION (BOSS RC-505 STYLE)
# ===========================================================================
with tab_looper:
    st.subheader("🔁 4-Track Live Loop Station")
    st.caption(
        "Layer up to 4 synced loops (beatbox, bass, hook, ad-libs) locked to your **Session BPM** "
        f"(**{st.session_state['studio_bpm']} BPM**), then tap the glowing pads LIVE to drop tracks in & out like a Boss RC-505!"
    )

    lp_c1, lp_c2, lp_c3 = st.columns([1.0, 1.4, 1.0], vertical_alignment="bottom")
    with lp_c1:
        bars_choice = st.segmented_control(
            "Loop length (bars)",
            list(LOOP_BAR_OPTIONS),
            default=int(st.session_state["loop_bars"]),
            help="How long each loop cycle is before it repeats: 1 bar = quick beatbox hit, 2 bars = classic groove, 4 bars = full hook phrase.",
        )
        if bars_choice:
            st.session_state["loop_bars"] = int(bars_choice)

    loop_tracks = st.session_state["loop_tracks"]
    with lp_c2:
        target_track_idx = st.selectbox(
            "Target loop track",
            range(len(LOOP_TRACK_NAMES)),
            format_func=lambda idx: (
                f"{LOOP_TRACK_NAMES[idx]} {'✅ Loaded' if loop_tracks[idx].get('audio_bytes') else '· Empty'}"
            ),
            help="Choose which of the 4 loop pads (Track 1–4) your next recording or loaded take goes into.",
        )

    with lp_c3:
        auto_sync_loop = st.toggle(
            "Auto-Trim & Bar-Sync WAV",
            value=True,
            help="Automatically trims dead silence at the start of your mic recording and snaps it to the exact bar length at your Session BPM so all 4 loops stay locked together.",
        )

    with st.container(border=True):
        lrec_col, lup_col = st.columns([1.3, 1.0], vertical_alignment="bottom")
        with lrec_col:
            loop_mic = st.audio_input(
                f"Record into {LOOP_TRACK_NAMES[target_track_idx]} (44.1 kHz WAV)",
                sample_rate=44100,
                key="looper_mic_input",
                help="Pop headphones on, turn on Metronome Click below if you want a count-in pulse, and record your loop layer.",
            )
        with lup_col:
            loop_upload = st.file_uploader(
                "Or drop a short loop / Voice Memo",
                type=["wav", "m4a", "mp4", "aac", "webm"],
                key="looper_file_import",
                help="Drop any short loop or iPhone Voice Memo straight onto the selected track pad.",
            )

        incoming_loop_bytes: bytes | None = None
        incoming_loop_name = ""
        if loop_mic is not None:
            incoming_loop_bytes = loop_mic.getvalue()
            incoming_loop_name = "loop_mic.wav"
        elif loop_upload is not None:
            incoming_loop_bytes = loop_upload.getvalue()
            incoming_loop_name = loop_upload.name

        if incoming_loop_bytes:
            ldigest = hashlib.sha256(incoming_loop_bytes).hexdigest()[:16] + f"_{target_track_idx}_{st.session_state['loop_bars']}"
            if ldigest != st.session_state["last_loop_digest"]:
                lcheck = inspect_vocal_bytes(incoming_loop_bytes, incoming_loop_name)
                if not lcheck["ok"]:
                    st.warning(lcheck["reason"])
                else:
                    final_bytes = (
                        trim_and_quantize_wav_loop(
                            incoming_loop_bytes,
                            bpm=st.session_state["studio_bpm"],
                            bars=st.session_state["loop_bars"],
                        )
                        if auto_sync_loop
                        else incoming_loop_bytes
                    )
                    st.session_state["loop_tracks"][target_track_idx] = {
                        "name": LOOP_TRACK_NAMES[target_track_idx],
                        "audio_bytes": final_bytes,
                        "clip_label": f"{st.session_state['loop_bars']}b @ {st.session_state['studio_bpm']} BPM",
                    }
                    st.session_state["last_loop_digest"] = ldigest
                    st.toast(f"Loaded loop into {LOOP_TRACK_NAMES[target_track_idx]}!")

        act_c1, act_c2, act_c3 = st.columns(3)
        with act_c1:
            if st.session_state["takes"]:
                if st.button(
                    "Load Booth Take → Track",
                    width="stretch",
                    help="Copies your currently selected Take from Tab 3 (Vocal Booth) onto this loop track.",
                ):
                    sel_take = st.session_state["takes"][
                        min(st.session_state["selected_take_idx"], len(st.session_state["takes"]) - 1)
                    ]
                    raw_t = sel_take["wav_bytes"]
                    synced_t = (
                        trim_and_quantize_wav_loop(
                            raw_t,
                            bpm=st.session_state["studio_bpm"],
                            bars=st.session_state["loop_bars"],
                        )
                        if auto_sync_loop
                        else raw_t
                    )
                    st.session_state["loop_tracks"][target_track_idx] = {
                        "name": LOOP_TRACK_NAMES[target_track_idx],
                        "audio_bytes": synced_t,
                        "clip_label": sel_take["label"][:22],
                    }
                    st.toast(f"Copied '{sel_take['label']}' → {LOOP_TRACK_NAMES[target_track_idx]}!")
                    st.rerun()
            else:
                st.caption("Tip: Record above or grab a take from Tab 3.")

        with act_c2:
            if st.button(
                "Clear Selected Track",
                width="stretch",
                help="Empties only the currently selected Track 1–4 pad.",
            ):
                st.session_state["loop_tracks"][target_track_idx] = {
                    "name": LOOP_TRACK_NAMES[target_track_idx],
                    "audio_bytes": b"",
                    "clip_label": "",
                }
                st.session_state["last_loop_digest"] = ""
                st.rerun()

        with act_c3:
            if st.button(
                "Clear All 4 Tracks",
                width="stretch",
                help="Resets all 4 loop station tracks to empty so you can start a fresh jam.",
            ):
                st.session_state["loop_tracks"] = [
                    {"name": name, "audio_bytes": b"", "clip_label": ""}
                    for name in LOOP_TRACK_NAMES
                ]
                st.session_state["last_loop_digest"] = ""
                st.rerun()

    st.iframe(
        looper_deck_html(
            tracks=st.session_state["loop_tracks"],
            bpm=st.session_state["studio_bpm"],
            bars=st.session_state["loop_bars"],
            is_pro=is_pro,
        ),
        height="content",
        alt="4-Track Live Loop Station with Boss RC-505 style mute pads, level faders, metronome click, and Master Loop WAV export",
    )

st.divider()
st.caption(
    "Jet's Sound Rocket Studio · iPhone-ready Web Audio beat maker & vocal booth. "
    "Rocket Pro subscriptions can be managed or cancelled anytime via the Stripe Billing Portal."
)
