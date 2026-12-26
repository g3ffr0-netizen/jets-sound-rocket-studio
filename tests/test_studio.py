"""Unit, DSP (Node.js), Billing, and Streamlit AppTest suite for Jet's Sound Rocket Studio v3.5."""

from __future__ import annotations

import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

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
    check_active_subscription_by_email,
    create_billing_portal_session,
    create_rocket_pro_payment_link,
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
    STYLE_OPTIONS,
    analyze_rhyme_scheme,
    build_bars_prompt,
    build_finish_bar_prompt,
    build_polish_draft_prompt,
    build_rhyme_bank_prompt,
    count_syllables_rough,
    extract_clean_bars,
    finish_bar,
    format_song_sheet,
    generate_bars,
    generate_rhyme_bank,
    parse_keywords,
    polish_draft,
)
from studio.project_vault import build_project_snapshot, export_project_json, import_project_json
from studio.vocal_booth import (
    AUTOTUNE_DSP_JS,
    PREFERRED_RECORDER_MIMES,
    encode_audio_b64,
    inspect_vocal_bytes,
    vocal_fx_player_html,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def _make_wav_bytes(freq_hz: float = 220.0, amp: float = 0.5, duration_s: float = 0.25) -> bytes:
    buf = io.BytesIO()
    sr = 44100
    n = int(sr * duration_s)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n):
            val = int(max(-1.0, min(1.0, amp * math.sin(2.0 * math.pi * freq_hz * i / sr))) * 32767)
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    return buf.getvalue()


class TestBeatAndAudioHtml(unittest.TestCase):
    def test_presets_and_kits_are_valid(self) -> None:
        self.assertGreaterEqual(len(DRUM_PRESETS), 8)
        self.assertGreaterEqual(len(MELODY_PRESETS), 6)
        self.assertIn("Country-Trap / Outlaw", DRUM_PRESETS)
        self.assertIn("Country Banjo / Twang", MELODY_PRESETS)
        self.assertIn("Country-Rap / Outlaw Trap", STYLE_OPTIONS)
        self.assertGreaterEqual(len(KIT_VOICINGS), 3)
        self.assertEqual(len(FREE_DRUM_PRESETS), 3)
        self.assertEqual(PREFERRED_RECORDER_MIMES, ("audio/mp4", "audio/aac", "audio/webm"))

        for name, preset in DRUM_PRESETS.items():
            self.assertGreaterEqual(preset["bpm"], 65, name)
            self.assertLessEqual(preset["bpm"], 165, name)
            for track in ("kick", "snare", "hat"):
                self.assertEqual(len(preset[track]), 16, f"{name}.{track}")

        for name, preset in MELODY_PRESETS.items():
            for track in ("bass", "chord", "bass_notes", "chord_roots"):
                self.assertEqual(len(preset[track]), 16, f"{name}.{track}")

    def test_html_components_are_offline_and_iphone_ready(self) -> None:
        samples = [
            ("beat_pro", beat_studio_html(compact=False, is_pro=True)),
            ("beat_free", beat_studio_html(compact=False, is_pro=False)),
            ("beat_compact", beat_studio_html(compact=True, is_pro=True)),
            (
                "vocal_fx_pro",
                vocal_fx_player_html(
                    wav_b64=encode_audio_b64(b"RIFFdemo"),
                    take_label="Take 1",
                    bpm=142,
                    kit_voicing="Opera Hall Stage",
                    custom_beat_b64=encode_audio_b64(b"BEAT"),
                    custom_beat_name="midnight.mp3",
                    is_pro=True,
                ),
            ),
            (
                "vocal_fx_free",
                vocal_fx_player_html(
                    wav_b64=encode_audio_b64(b"RIFFdemo"),
                    take_label="Take 1",
                    bpm=142,
                    is_pro=False,
                ),
            ),
            ("focus_zone", binaural_zone_html()),
            (
                "looper_pro",
                looper_deck_html(
                    tracks=[{"name": LOOP_TRACK_NAMES[0], "audio_bytes": b"RIFFdemo", "clip_label": "2b @ 120 BPM"}],
                    bpm=120,
                    bars=2,
                    is_pro=True,
                ),
            ),
            (
                "looper_free",
                looper_deck_html(tracks=[], bpm=120, bars=2, is_pro=False),
            ),
        ]
        for label, html in samples:
            self.assertNotRegex(html, r"https?://", f"{label} must have zero external URLs/CDNs")
            stripped = re.sub(r"const CFG = .*?;", "const CFG = {};", html)
            self.assertNotIn("{{", stripped, f"{label} has unescaped double open braces")
            self.assertNotIn("}}", stripped, f"{label} has unescaped double close braces")

        self.assertIn("kitSelect", samples[0][1])
        self.assertIn("breakdownSelect", samples[0][1])
        self.assertIn("halftime", samples[0][1])
        self.assertIn("snare_build", samples[0][1])
        self.assertIn("acapella", samples[0][1])
        self.assertIn("808 COWBELL", samples[0][1])
        self.assertIn("DJ AIRHORN", samples[0][1])
        self.assertIn("DRILL / DUB SIREN", samples[0][1])
        self.assertIn("VINYL SCRATCH", samples[0][1])
        self.assertIn("Rocket Pro", samples[1][1])
        self.assertIn("Breakdown Styles (Rocket Pro)", samples[1][1])
        self.assertIn("Headphone / AirPods Sync Offset", samples[3][1])
        self.assertIn("detectSupportedRecorderMime", samples[3][1])
        self.assertIn("15s Free Auto-Tune Preview", samples[4][1])
        self.assertIn("Cher / Travis", samples[3][1])
        self.assertIn("voiceFx", samples[3][1])
        self.assertIn("SOUND ROCKET · 4s FLASH", samples[5][1])
        self.assertIn("bounceLoopMixWav", samples[6][1])
        self.assertIn("Rocket Pro", samples[7][1])

    def test_trim_and_quantize_wav_loop_trims_silence_and_snaps_to_bars(self) -> None:
        sr = 44100
        # Build 0.4s silence + 0.6s audible 220Hz tone = 1.0s total WAV
        silence = [0] * int(sr * 0.4)
        tone = [int(0.5 * math.sin(2.0 * math.pi * 220.0 * i / sr) * 32767) for i in range(int(sr * 0.6))]
        all_samples = silence + tone
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(struct.pack(f"<{len(all_samples)}h", *all_samples))

        quantized = trim_and_quantize_wav_loop(buf.getvalue(), bpm=120, bars=1)
        with wave.open(io.BytesIO(quantized), "rb") as out_wf:
            dur_s = out_wf.getnframes() / float(out_wf.getframerate())
            pcm = out_wf.readframes(out_wf.getnframes())
        # 1 bar @ 120 BPM = 2.000 seconds exactly
        self.assertAlmostEqual(dur_s, 2.0, delta=0.01)
        # First 40ms should now contain audible energy (leading 400ms silence was trimmed)
        early = struct.unpack(f"<{int(sr * 0.04)}h", pcm[: int(sr * 0.04) * 2])
        self.assertGreater(max(abs(x) for x in early), 2000)
        self.assertEqual(LOOP_BAR_OPTIONS, (1, 2, 4))

    def test_inspect_vocal_bytes_rejects_silent_wav_and_accepts_iphone_m4a(self) -> None:
        audible = _make_wav_bytes(freq_hz=220.0, amp=0.45)
        res_ok = inspect_vocal_bytes(audible, "take.wav")
        self.assertTrue(res_ok["ok"])
        self.assertEqual(res_ok["format"], "audio/wav")
        self.assertGreater(res_ok["peak"], 0.3)

        silent = _make_wav_bytes(freq_hz=220.0, amp=0.0)
        res_silent = inspect_vocal_bytes(silent, "silent.wav")
        self.assertFalse(res_silent["ok"])
        self.assertIn("silent", res_silent["reason"].lower())

        fake_m4a = b"\x00\x00\x00\x20ftypM4A " + b"\x01" * 128
        res_m4a = inspect_vocal_bytes(fake_m4a, "voice_memo.m4a")
        self.assertTrue(res_m4a["ok"])
        self.assertEqual(res_m4a["format"], "audio/mp4")

    def test_html_script_injection_escaping(self) -> None:
        evil = "</script><script>alert(1)</script>"
        beat_html = beat_studio_html(teleprompter_text=evil)
        self.assertNotIn("</script><script>", beat_html)
        self.assertIn("\\u003c/script\\u003e", beat_html)

        fx_html = vocal_fx_player_html(wav_b64="AAAA", take_label=evil, custom_beat_name=evil, bpm=120)
        self.assertNotIn("</script><script>", fx_html)
        self.assertIn("\\u003c/script\\u003e", fx_html)

    def test_autotune_yin_pitch_detector_and_shifter_dsp(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        js_test = AUTOTUNE_DSP_JS + r"""
const sr = 44100;
const n = 4096;
const input = new Float32Array(n);
for (let i = 0; i < n; i++) input[i] = 0.6 * Math.sin(2 * Math.PI * 212.0 * i / sr);

const detectedIn = detectPitchYIN(input.subarray(1024, 2048), sr, 78, 520);
const tuned = applyScaleLockAutoTune(input, sr, 9, 1.0, false, 0);
const detectedOut = detectPitchYIN(tuned.subarray(1536, 2560), sr, 78, 520);

let hasNaN = false;
for (let i = 0; i < tuned.length; i++) if (!Number.isFinite(tuned[i])) hasNaN = true;

console.log(JSON.stringify({ detectedIn, detectedOut, hasNaN }));
"""
        proc = subprocess.run([node, "-e", js_test], capture_output=True, text=True, check=True)
        res = json.loads(proc.stdout.strip())
        self.assertFalse(res["hasNaN"])
        self.assertAlmostEqual(res["detectedIn"], 212.0, delta=2.5)
        self.assertGreater(res["detectedOut"], 216.0)
        self.assertLess(res["detectedOut"], 224.0)


    def test_fixed_pitch_shift_deep_drill_dsp(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        js_test = AUTOTUNE_DSP_JS + r"""
const sr = 44100;
const n = 8192;
const input = new Float32Array(n);
for (let i = 0; i < n; i++) input[i] = 0.6 * Math.sin(2 * Math.PI * 220.0 * i / sr);
const shifted = applyFixedPitchShift(input, sr, -4, 0);
const detected = detectPitchYIN(shifted.subarray(3072, 4096), sr, 70, 600);
let hasNaN = false;
for (let i = 0; i < shifted.length; i++) if (!Number.isFinite(shifted[i])) hasNaN = true;
console.log(JSON.stringify({ detected, hasNaN }));
"""
        proc = subprocess.run([node, "-e", js_test], capture_output=True, text=True, check=True)
        res = json.loads(proc.stdout.strip())
        self.assertFalse(res["hasNaN"])
        self.assertAlmostEqual(res["detected"], 174.6, delta=6.0)


class TestRocketProBilling(unittest.TestCase):
    def test_billing_disabled_by_default(self) -> None:
        with patch.dict(os.environ, {"STRIPE_SECRET_KEY": "", "STRIPE_MONTHLY_LINK": ""}, clear=False):
            cfg = load_rocket_billing_config(None)
            self.assertFalse(cfg.enabled)

    def test_vip_and_active_subscription_check(self) -> None:
        self.assertTrue(verify_vip_code("JET2027", ("JET2027",)))
        self.assertFalse(verify_vip_code("NOPE", ("JET2027",)))

        def fake_get(path: str, secret_key: str, params=None):
            if path == "/customers":
                return {"data": [{"id": "cus_jet_1"}]}
            if path == "/subscriptions":
                return {"data": [{"id": "sub_1", "status": "active"}]}
            return {"data": []}

        with patch("studio.billing._stripe_get", side_effect=fake_get):
            res = check_active_subscription_by_email("jet@example.com", "sk_test_mock")
            self.assertTrue(res["active"])
            self.assertEqual(res["customer_id"], "cus_jet_1")

    def test_billing_portal_and_payment_link_creation(self) -> None:
        with patch("studio.billing._stripe_post", return_value={"id": "bps_1", "url": "https://billing.stripe.com/s/1"}):
            p = create_billing_portal_session("cus_jet_1", "https://example.com/", "sk_test_mock")
            self.assertTrue(p["ok"])
            self.assertIn("billing.stripe.com", p["url"])

        calls: list[tuple[str, dict[str, str]]] = []

        def fake_post(path: str, secret_key: str, params=None):
            params = dict(params or {})
            calls.append((path, params))
            if path == "/products":
                return {"id": "prod_rocket_1"}
            if path == "/prices":
                return {"id": "price_rocket_1"}
            if path == "/payment_links":
                if "payment_method_types[1]" in params:
                    raise RuntimeError("link not enabled")
                return {"id": "plink_rocket_1", "url": "https://buy.stripe.com/test_rocket_599"}
            return {}

        with patch("studio.billing._stripe_post", side_effect=fake_post):
            res = create_rocket_pro_payment_link("sk_test_mock")
            self.assertEqual(res["url"], "https://buy.stripe.com/test_rocket_599")
            self.assertEqual(res["payment_method_types"], ["card"])
            price_params = [p for path, p in calls if path == "/prices"][0]
            self.assertEqual(price_params["currency"], "aud")
            self.assertEqual(price_params["unit_amount"], "599")
            self.assertEqual(price_params["recurring[interval]"], "month")
            link_params = [p for path, p in calls if path == "/payment_links"][-1]
            self.assertIn("?checkout=success", link_params["after_completion[redirect][url]"])


class TestLyricAuthAndVault(unittest.TestCase):
    def test_default_model_is_gemini_3_5_flash_lite(self) -> None:
        self.assertEqual(DEFAULT_GEMINI_MODEL, "gemini-3.5-flash-lite")

    def test_project_vault_round_trip(self) -> None:
        snap = build_project_snapshot(
            title="Midnight Rocket",
            drum_dna="Sydney / Melb Grime 140",
            melody_dna="G-Funk High Whistle",
            kit_voicing="Opera Hall Stage",
            key_name="D Minor",
            bpm=140,
            sections={"Hook": "Lift off", "Verse 1": "Coastline midnight"},
        )
        raw = export_project_json(snap)
        restored = import_project_json(raw)
        self.assertEqual(restored["title"], "Midnight Rocket")
        self.assertEqual(restored["kit_voicing"], "Opera Hall Stage")

    def test_multi_member_studio_pass_auth(self) -> None:
        codes = parse_member_codes("JET2027", "VIP01:Producer,MATE02:Guest")
        self.assertTrue(verify_studio_pass("JET2027", codes)["ok"])
        self.assertEqual(verify_studio_pass("VIP01", codes)["member"], "Producer")
        self.assertFalse(verify_studio_pass("WRONG", codes)["ok"])

    def test_keyword_parsing_syllables_and_rhyme_radar(self) -> None:
        kws = parse_keywords("midnight, rocket; stage\nmidnight,  coast ")
        self.assertEqual(kws, ["midnight", "rocket", "stage", "coast"])
        self.assertGreaterEqual(count_syllables_rough("Sound Rocket climbing straight into the night"), 9)
        radar = analyze_rhyme_scheme(
            "Headphones tight when the bass hits the floor\n"
            "Came from the coast, kickin' down the door\n"
            "Count four beats 'til I step in the light\n"
            "Sound Rocket climbing straight into the night"
        )
        self.assertEqual(radar[0]["tag"], radar[1]["tag"])
        self.assertEqual(radar[2]["tag"], radar[3]["tag"])
        self.assertIn("# Midnight Rocket", format_song_sheet("Midnight Rocket", {"Hook": "Lift off"}))

    def test_prompt_builders_and_offline_fallbacks(self) -> None:
        self.assertIn("Option 1", build_bars_prompt(["rocket"], "Trap 808", "Raw & Gritty", 8))
        self.assertIn("syllables", build_finish_bar_prompt("Stepped in the booth", "Trap 808"))
        self.assertIn("Multi-Syllable", build_rhyme_bank_prompt("rocket", "90s Boom Bap"))
        self.assertIn("Studio Flip", build_polish_draft_prompt("rough line", "Trap 808", "Raw & Gritty"))

        with patch.dict(os.environ, {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": ""}, clear=False):
            r1 = generate_bars(keywords=["rocket"], style="Aussie / UK Drill", mood="Confident & Focused")
            self.assertEqual(r1["mode"], "offline")
            self.assertGreaterEqual(len(extract_clean_bars(r1["text"], 1).splitlines()), 4)
            self.assertEqual(finish_bar(setup_line="Line one", style="Trap 808")["mode"], "offline")
            self.assertEqual(generate_rhyme_bank(word="rocket", style="90s Boom Bap")["mode"], "offline")
            self.assertEqual(polish_draft(draft_text="rough", style="Trap 808", mood="Raw & Gritty")["mode"], "offline")


class TestToneAndPackaging(unittest.TestCase):
    def test_zero_preachy_copy_and_no_secret_keys(self) -> None:
        forbidden = re.compile(r"\b(meth|rehab|addict|addiction|drug|drugs|mental illness|adhd)\b", re.I)
        secret_pattern = re.compile(r"sk_(test|live)_[A-Za-z0-9]{20,}")
        files = [
            REPO_ROOT / "app.py",
            REPO_ROOT / "README.md",
            *(REPO_ROOT / "studio").glob("*.py"),
            *(REPO_ROOT / "scripts").glob("*.py"),
        ]
        for path in files:
            content = path.read_text(encoding="utf-8")
            self.assertIsNone(forbidden.search(content), f"Clinical/preachy word in {path.name}")
            self.assertIsNone(secret_pattern.search(content), f"Stripe secret key in {path.name}")

    def test_dockerfile_has_no_utf8_bom(self) -> None:
        raw = (REPO_ROOT / "Dockerfile").read_bytes()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "Dockerfile must not have UTF-8 BOM")
        self.assertIn(b"0.0.0.0", raw)
        self.assertIn(b"${PORT:-8080}", raw)


class TestStreamlitApp(unittest.TestCase):
    def test_app_boots_unlocked_without_password(self) -> None:
        with patch.dict(
            os.environ,
            {"APP_PASSWORD": "", "STUDIO_PASS_CODES": "", "STRIPE_SECRET_KEY": "", "STRIPE_MONTHLY_LINK": "", "GEMINI_API_KEY": ""},
            clear=False,
        ):
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception, f"App raised exception: {at.exception}")
            self.assertEqual(len(at.tabs), 4)

    def test_app_password_gate_blocks_and_unlocks(self) -> None:
        with patch.dict(
            os.environ,
            {"APP_PASSWORD": "JET2027", "STUDIO_PASS_CODES": "VIP01:Guest", "STRIPE_SECRET_KEY": "", "STRIPE_MONTHLY_LINK": "", "GEMINI_API_KEY": ""},
            clear=False,
        ):
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.tabs), 0)

            at.text_input[0].set_value("WRONG")
            at.button[0].click().run()
            self.assertEqual(len(at.tabs), 0)

            at.text_input[0].set_value("VIP01")
            at.button[0].click().run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.tabs), 4)

    def test_app_freemium_checkout_success_banner(self) -> None:
        with patch.dict(
            os.environ,
            {
                "APP_PASSWORD": "JET2027",
                "STRIPE_SECRET_KEY": "sk_test_mock_only",
                "STRIPE_MONTHLY_LINK": "https://buy.stripe.com/test_rocket",
                "GEMINI_API_KEY": "",
            },
            clear=False,
        ):
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=15)
            at.query_params["checkout"] = "success"
            at.run()
            self.assertFalse(at.exception, f"App raised exception: {at.exception}")
            self.assertEqual(len(at.tabs), 4)
            self.assertTrue(any("Rocket Pro" in s.value for s in at.success))


if __name__ == "__main__":
    unittest.main()
