"""Unit and Streamlit AppTest suite for Jet's Sound Rocket Studio v2."""

from __future__ import annotations

import os
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from studio.beat_engine import DRUM_PRESETS, KEY_ROOT_MIDI, MELODY_PRESETS, beat_studio_html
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
from studio.vocal_booth import encode_audio_b64, vocal_fx_player_html

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestBeatAndAudioHtml(unittest.TestCase):
    def test_presets_have_valid_16_step_patterns(self) -> None:
        self.assertGreaterEqual(len(DRUM_PRESETS), 7)
        self.assertGreaterEqual(len(MELODY_PRESETS), 5)
        self.assertIn("Sydney / Melb Grime 140", DRUM_PRESETS)
        self.assertIn("West Coast G-Funk", DRUM_PRESETS)
        self.assertIn("G-Funk High Whistle", MELODY_PRESETS)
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

        # Verify v2 Pro capabilities exist in rendered HTML
        self.assertIn("bounceBeatLoopWav", samples[0][1])
        self.assertIn("btnDropDrums", samples[0][1])
        self.assertIn("bounceMasterMixWav", samples[2][1])
        self.assertIn("chkDouble", samples[2][1])
        self.assertIn("nudgeSlider", samples[2][1])
        self.assertIn("flashWord", samples[3][1])

    def test_html_script_injection_escaping(self) -> None:
        evil = "</script><script>alert(1)</script>"
        beat_html = beat_studio_html(teleprompter_text=evil)
        self.assertNotIn("</script><script>", beat_html)
        self.assertIn("\\u003c/script\\u003e", beat_html)

        fx_html = vocal_fx_player_html(wav_b64="AAAA", take_label=evil, custom_beat_name=evil, bpm=120)
        self.assertNotIn("</script><script>", fx_html)
        self.assertIn("\\u003c/script\\u003e", fx_html)


class TestLyricEngine(unittest.TestCase):
    def test_default_model_is_gemini_3_5_flash_lite(self) -> None:
        self.assertEqual(DEFAULT_GEMINI_MODEL, "gemini-3.5-flash-lite")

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
        self.assertIn("[Hook]", sheet)
        self.assertIn("[Verse 1]", sheet)

    def test_prompt_builders(self) -> None:
        p1 = build_bars_prompt(["rocket", "stage"], "Cinematic Opera-Rap", "Dark & Cinematic", 8)
        self.assertIn("rocket, stage", p1)
        self.assertIn("Option 1", p1)

        p2 = build_finish_bar_prompt("Stepped on the stage with the bass vibrating", "Aussie / UK Drill", ["crown"])
        self.assertIn("syllables", p2)
        self.assertIn("crown", p2)

        p3 = build_rhyme_bank_prompt("symphony", "90s Boom Bap")
        self.assertIn("symphony", p3)
        self.assertIn("Multi-Syllable", p3)

        p4 = build_polish_draft_prompt("rough notes on my phone\nready for the stage", "Sydney / Melb Grime 140", "Raw & Gritty")
        self.assertIn("Tightened Original", p4)
        self.assertIn("Studio Flip", p4)

    def test_offline_fallbacks_work_without_api_key(self) -> None:
        with patch.dict(os.environ, {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": ""}, clear=False):
            r1 = generate_bars(
                keywords=["rocket", "coast", "stage"],
                style="Aussie / UK Drill",
                mood="Confident & Focused",
                bar_count=8,
            )
            self.assertEqual(r1["mode"], "offline")
            self.assertIn("### Option 1", r1["text"])
            extracted = extract_clean_bars(r1["text"], 1)
            self.assertGreaterEqual(len(extracted.splitlines()), 4)

            r2 = finish_bar(setup_line="Headphones locked when the drums drop low", style="Trap 808")
            self.assertEqual(r2["mode"], "offline")
            self.assertIn("Continuation 1", r2["text"])

            r3 = generate_rhyme_bank(word="rocket", style="90s Boom Bap")
            self.assertEqual(r3["mode"], "offline")
            self.assertIn("Multi-Syllable", r3["text"])

            r4 = polish_draft(draft_text="stepped in the booth\nmade the room shake", style="Trap 808", mood="Raw & Gritty")
            self.assertEqual(r4["mode"], "offline")
            self.assertIn("Tightened Original", r4["text"])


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
        with patch.dict(os.environ, {"APP_PASSWORD": "", "GEMINI_API_KEY": ""}, clear=False):
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception, f"App raised exception: {at.exception}")
            titles = [t.value for t in at.title]
            self.assertTrue(any("Jet's Sound Rocket Studio" in t for t in titles))
            self.assertEqual(len(at.tabs), 3)

    def test_app_password_gate_blocks_and_unlocks(self) -> None:
        with patch.dict(os.environ, {"APP_PASSWORD": "JET2027", "GEMINI_API_KEY": ""}, clear=False):
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.tabs), 0, "Tabs must stay hidden behind Studio Pass gate")

            at.text_input[0].set_value("WRONG")
            at.button[0].click().run()
            self.assertEqual(len(at.tabs), 0)
            self.assertTrue(len(at.error) >= 1)

            at.text_input[0].set_value("JET2027")
            at.button[0].click().run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.tabs), 3)


if __name__ == "__main__":
    unittest.main()
