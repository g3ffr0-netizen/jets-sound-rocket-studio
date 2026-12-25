"""Unit, DSP (Node.js), and Streamlit AppTest suite for Jet's Sound Rocket Studio v3."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import unittest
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
from studio.focus_zone import binaural_zone_html
from studio.lyric_engine import (
    DEFAULT_GEMINI_MODEL,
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
from studio.vocal_booth import AUTOTUNE_DSP_JS, encode_audio_b64, vocal_fx_player_html

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestBeatAndAudioHtml(unittest.TestCase):
    def test_presets_and_kits_are_valid(self) -> None:
        self.assertGreaterEqual(len(DRUM_PRESETS), 7)
        self.assertGreaterEqual(len(MELODY_PRESETS), 5)
        self.assertGreaterEqual(len(KIT_VOICINGS), 3)
        self.assertIn("Heavy 808 Studio", KIT_VOICINGS)
        self.assertIn("Dusty Vinyl Crate", KIT_VOICINGS)
        self.assertIn("Opera Hall Stage", KIT_VOICINGS)
        self.assertGreaterEqual(len(KEY_ROOT_MIDI), 5)

        for name, preset in DRUM_PRESETS.items():
            self.assertGreaterEqual(preset["bpm"], 65, name)
            self.assertLessEqual(preset["bpm"], 165, name)
            for track in ("kick", "snare", "hat"):
                self.assertEqual(len(preset[track]), 16, f"{name}.{track}")

        for name, preset in MELODY_PRESETS.items():
            for track in ("bass", "chord", "bass_notes", "chord_roots"):
                self.assertEqual(len(preset[track]), 16, f"{name}.{track}")

    def test_html_components_are_offline_and_clean(self) -> None:
        samples = [
            ("beat_full", beat_studio_html(compact=False)),
            ("beat_compact", beat_studio_html(compact=True)),
            (
                "vocal_fx",
                vocal_fx_player_html(
                    wav_b64=encode_audio_b64(b"RIFFdemo"),
                    take_label="Take 1",
                    bpm=142,
                    kit_voicing="Opera Hall Stage",
                    custom_beat_b64=encode_audio_b64(b"BEAT"),
                    custom_beat_name="midnight.mp3",
                ),
            ),
            ("focus_zone", binaural_zone_html()),
        ]
        for label, html in samples:
            self.assertNotRegex(html, r"https?://", f"{label} must have zero external URLs/CDNs")
            stripped = re.sub(r"const CFG = .*?;", "const CFG = {};", html)
            self.assertNotIn("{{", stripped, f"{label} has unescaped double open braces")
            self.assertNotIn("}}", stripped, f"{label} has unescaped double close braces")

        self.assertIn("kitSelect", samples[0][1])
        self.assertIn("bounceBeatLoopWav", samples[0][1])
        self.assertIn("applyScaleLockAutoTune", samples[2][1])
        self.assertIn("bounceMasterMixWav", samples[2][1])
        self.assertIn("flashWord", samples[3][1])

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
        # Feed a 212 Hz sine wave (flat of A3 = 220 Hz, valid note in A Minor / rootPitchClass=9)
        # and verify YIN detects ~212 Hz and Scale-Lock Auto-Tune shifts it cleanly upward toward 220 Hz!
        js_test = AUTOTUNE_DSP_JS + r"""
const sr = 44100;
const n = 4096;
const input = new Float32Array(n);
for (let i = 0; i < n; i++) input[i] = 0.6 * Math.sin(2 * Math.PI * 212.0 * i / sr);

const detectedIn = detectPitchYIN(input.subarray(1024, 2048), sr, 78, 520);
const tuned = applyScaleLockAutoTune(input, sr, 9, 1.0, false);
const detectedOut = detectPitchYIN(tuned.subarray(1536, 2560), sr, 78, 520);

let hasNaN = false;
for (let i = 0; i < tuned.length; i++) if (!Number.isFinite(tuned[i])) hasNaN = true;

console.log(JSON.stringify({ detectedIn, detectedOut, hasNaN }));
"""
        proc = subprocess.run([node, "-e", js_test], capture_output=True, text=True, check=True)
        import json

        res = json.loads(proc.stdout.strip())
        self.assertFalse(res["hasNaN"])
        self.assertAlmostEqual(res["detectedIn"], 212.0, delta=2.5)
        self.assertGreater(res["detectedOut"], 216.0, "Auto-Tune should pull flat 212 Hz up toward 220 Hz")
        self.assertLess(res["detectedOut"], 224.0)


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
        self.assertEqual(restored["sections"]["Hook"], "Lift off")
        self.assertEqual(restored["sections"]["Verse 2"], "")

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
        self.assertEqual(len(radar), 4)
        self.assertEqual(radar[0]["tag"], radar[1]["tag"])
        self.assertEqual(radar[2]["tag"], radar[3]["tag"])
        self.assertNotEqual(radar[0]["tag"], radar[2]["tag"])

        sheet = format_song_sheet("Midnight Rocket", {"Hook": "Lift off", "Verse 1": "Line one"})
        self.assertIn("# Midnight Rocket", sheet)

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
    def test_zero_preachy_or_clinical_copy_in_app(self) -> None:
        forbidden = re.compile(r"\b(meth|rehab|addict|addiction|drug|drugs|mental illness|adhd)\b", re.I)
        files = [
            REPO_ROOT / "app.py",
            REPO_ROOT / "README.md",
            *(REPO_ROOT / "studio").glob("*.py"),
        ]
        for path in files:
            content = path.read_text(encoding="utf-8")
            self.assertIsNone(
                forbidden.search(content),
                f"Studio UI/module {path.name} should stay pure studio-cool without clinical/preachy terms.",
            )

    def test_dockerfile_has_no_utf8_bom(self) -> None:
        raw = (REPO_ROOT / "Dockerfile").read_bytes()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "Dockerfile must not have UTF-8 BOM")
        self.assertIn(b"0.0.0.0", raw)
        self.assertIn(b"${PORT:-8080}", raw)


class TestStreamlitApp(unittest.TestCase):
    def test_app_boots_unlocked_without_password(self) -> None:
        with patch.dict(
            os.environ,
            {"APP_PASSWORD": "", "STUDIO_PASS_CODES": "", "GEMINI_API_KEY": ""},
            clear=False,
        ):
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception, f"App raised exception: {at.exception}")
            titles = [t.value for t in at.title]
            self.assertTrue(any("Jet's Sound Rocket Studio" in t for t in titles))
            self.assertEqual(len(at.tabs), 3)

    def test_app_password_gate_blocks_and_unlocks(self) -> None:
        with patch.dict(
            os.environ,
            {"APP_PASSWORD": "JET2027", "STUDIO_PASS_CODES": "VIP01:Guest", "GEMINI_API_KEY": ""},
            clear=False,
        ):
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.tabs), 0)

            at.text_input[0].set_value("WRONG")
            at.button[0].click().run()
            self.assertEqual(len(at.tabs), 0)
            self.assertTrue(len(at.error) >= 1)

            at.text_input[0].set_value("VIP01")
            at.button[0].click().run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.tabs), 3)


if __name__ == "__main__":
    unittest.main()
