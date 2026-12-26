"""Keyword-to-Bars AI Lyric Co-Writer, Freestyle Polisher, Multisyllabic Rhyme Lab & Rhyme Radar."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

STYLE_OPTIONS: list[str] = [
    "Aussie / UK Drill",
    "Country-Rap / Outlaw Trap",
    "Sydney / Melb Grime 140",
    "Trap 808",
    "Cinematic Opera-Rap",
    "West Coast G-Funk",
    "90s Boom Bap",
    "Melodic Hook",
    "Storytelling 16-Bar",
]

MOOD_OPTIONS: list[str] = [
    "Confident & Focused",
    "Dark & Cinematic",
    "Late-Night Reflective",
    "High-Energy Hype",
    "Raw & Gritty",
]

SONG_SECTIONS: list[str] = ["Hook", "Verse 1", "Verse 2", "Bridge / Outro"]

LYRIC_SYSTEM_PROMPT = """You are a sharp, modern hip-hop lyric co-writer inside Jet's Sound Rocket Studio.
Your job is to help the artist break writer's block fast with punchy, rhythmic, performance-ready bars.

RULES:
- Keep every bar rhythmic, natural to rap out loud, and packed with crisp multisyllabic and internal rhymes.
- Match the requested sub-genre cadence (Drill, Grime, Trap, Opera-Rap, West Coast, Boom Bap, Melodic Hook, or Storytelling).
- Preserve the artist's voice, grit, and intent — never lecture, preach, moralize, or sound stiff.
- Keep output crisp, scannable, and ready to drop straight onto a vocal booth teleprompter.
- Avoid clichés and filler rhymes; favor vivid imagery, punchlines, and rhythmic pocket."""


def resolve_gemini_api_key(explicit_key: str | None = None) -> str:
    """Resolve Gemini API key from explicit override or environment variables."""
    if explicit_key and explicit_key.strip():
        return explicit_key.strip()
    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = os.getenv(env_name, "").strip()
        if val:
            return val
    return ""


def resolve_gemini_model() -> str:
    """Resolve Gemini model name, defaulting to gemini-3.5-flash-lite."""
    env_model = os.getenv("GEMINI_MODEL", "").strip()
    return env_model or DEFAULT_GEMINI_MODEL


def parse_keywords(raw: str) -> list[str]:
    """Split comma/newline/semicolon-separated keywords cleanly."""
    parts = re.split(r"[,;\n]+", raw or "")
    cleaned: list[str] = []
    seen: set[str] = set()
    for p in parts:
        token = p.strip()
        if token and token.lower() not in seen:
            cleaned.append(token)
            seen.add(token.lower())
    return cleaned[:8]


def count_syllables_rough(line: str) -> int:
    """Estimate syllable count of a rap line for cadence matching."""
    words = re.findall(r"[A-Za-z]+", line or "")
    if not words:
        return 0
    total = 0
    for word in words:
        w = word.lower()
        groups = re.findall(r"[aeiouy]+", w)
        count = len(groups)
        if w.endswith("e") and count > 1 and not w.endswith("le"):
            count -= 1
        total += max(1, count)
    return total


def _end_rhyme_key(line: str) -> str:
    """Compute a lightweight phonetic end-rhyme bucket from the last word of a bar."""
    words = re.findall(r"[A-Za-z]+", (line or "").lower())
    if not words:
        return ""
    last = words[-1]
    # Strip trailing silent 'e' for matching (e.g., night/light/strike/mic -> i-sound)
    core = last[:-1] if (last.endswith("e") and len(last) > 3 and not last.endswith("le")) else last
    m = re.search(r"([aeiouy]+[^aeiouy]*)$", core)
    if not m:
        return core[-2:]
    tail = m.group(1)
    # Normalize common slant/homophone endings
    tail = re.sub(r"igh(t?)$", r"i\1", tail)
    tail = re.sub(r"ck$", "k", tail)
    tail = re.sub(r"c$", "k", tail)
    tail = re.sub(r"y$", "i", tail)
    return tail[:3]


def analyze_rhyme_scheme(text: str) -> list[dict[str, Any]]:
    """Return per-bar syllable count and Genius-style rhyme scheme tags (A, B, C...)."""
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    buckets: dict[str, str] = {}
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    results: list[dict[str, Any]] = []
    for ln in lines:
        if ln.startswith("[") and ln.endswith("]"):
            results.append({"line": ln, "syllables": 0, "tag": "SEC", "end_word": ""})
            continue
        key = _end_rhyme_key(ln)
        if key not in buckets:
            buckets[key] = alphabet[len(buckets) % len(alphabet)]
        words = re.findall(r"[A-Za-z']+", ln)
        results.append(
            {
                "line": ln,
                "syllables": count_syllables_rough(ln),
                "tag": buckets[key],
                "end_word": words[-1] if words else "",
            }
        )
    return results


def format_song_sheet(title: str, sections: dict[str, str]) -> str:
    """Compile a clean multi-section studio song sheet for download or full-song teleprompter."""
    header = (title or "Untitled Sound Rocket Track").strip()
    blocks: list[str] = [f"# {header}", ""]
    for sec in SONG_SECTIONS:
        body = (sections.get(sec) or "").strip()
        if body:
            blocks.append(f"[{sec}]")
            blocks.append(body)
            blocks.append("")
    return "\n".join(blocks).strip() + "\n"


def build_bars_prompt(
    keywords: list[str],
    style: str,
    mood: str,
    bar_count: int = 8,
) -> str:
    """Build prompt for Keywords -> 3 distinct bar/hook options."""
    kw_str = ", ".join(keywords) if keywords else "rocket, midnight, focus, stage"
    bars = max(4, min(16, int(bar_count)))
    return (
        f"Style: {style}\n"
        f"Mood: {mood}\n"
        f"Length per option: {bars} bars\n"
        f"Must weave in these keywords naturally: {kw_str}\n\n"
        "Write 3 distinct options so the artist can pick their favorite pocket:\n"
        "### Option 1 — Tight Pocket\n"
        "### Option 2 — Multisyllabic Flex\n"
        "### Option 3 — Anthem / Hook Angle\n\n"
        "Put one bar per line so any option can be loaded directly onto a vocal booth teleprompter. "
        "Keep each option tight, punchy, and ready to spit."
    )


def build_finish_bar_prompt(
    setup_line: str,
    style: str,
    keywords: list[str] | None = None,
) -> str:
    """Build prompt for Finish My Bar -> 3 punchline continuations."""
    syls = count_syllables_rough(setup_line)
    kw_line = f"Optional keywords to weave in: {', '.join(keywords)}\n" if keywords else ""
    return (
        f"Style: {style}\n"
        f"Artist's setup line (~{syls} syllables): \"{setup_line.strip()}\"\n"
        f"{kw_line}\n"
        "Give 3 sharp 2-bar continuations (each repeating the setup line + a killer follow-up bar "
        "that matches the syllable pocket and lands a strong multisyllabic or internal rhyme).\n"
        "Format as:\n"
        "### Continuation 1\n[Setup line]\n[Follow-up bar]\n*Rhyme pocket:* [short callout]\n\n"
        "### Continuation 2\n...\n\n"
        "### Continuation 3\n..."
    )


def build_rhyme_bank_prompt(word: str, style: str) -> str:
    """Build prompt for Multisyllabic & Slant Rhyme Bank."""
    target = (word or "rocket").strip()
    return (
        f"Target word or end-phrase: \"{target}\"\n"
        f"Style context: {style}\n\n"
        "Build a studio rhyme sheet with 3 crisp sections:\n"
        "### 1. Punchy Perfect & Near Rhymes (8 words)\n"
        "### 2. Multi-Syllable / Mosaic Rhymes (8 two-to-four syllable phrases that bend the vowels)\n"
        "### 3. 2 Quick Starter Couplets using these rhymes\n"
        "Keep it tight and usable mid-session."
    )


def build_polish_draft_prompt(draft_text: str, style: str, mood: str) -> str:
    """Build prompt for Flip My Freestyle / Polish Draft."""
    return (
        f"Style: {style}\n"
        f"Mood: {mood}\n"
        "Here is the artist's rough freestyle / notes draft:\n"
        f"\"\"\"\n{draft_text.strip()}\n\"\"\"\n\n"
        "Keep their exact story, vibe, and raw voice, but sharpen the syllable cadence and multisyllabic rhymes "
        "so it hits cleanly over a beat. Return 2 crisp versions:\n"
        "### Option 1 — Tightened Original (stays closest to their exact words)\n"
        "### Option 2 — Studio Flip (punchier internal rhymes & harder pocket)\n"
        "Put one bar per line so either version drops straight onto the teleprompter."
    )


def _call_gemini_text(prompt: str, api_key: str, model: str) -> str:
    """Call Gemini via google-genai SDK if installed, else pure-stdlib REST."""
    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore

        client = genai.Client(api_key=api_key)
        resp = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=LYRIC_SYSTEM_PROMPT,
                temperature=0.85,
                max_output_tokens=950,
            ),
        )
        text = getattr(resp, "text", None)
        if text:
            return text.strip()
    except ImportError:
        pass

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    body = {
        "system_instruction": {"parts": [{"text": LYRIC_SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.85, "maxOutputTokens": 950},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:350]
        raise RuntimeError(f"Gemini API HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error contacting Gemini API: {exc.reason}") from exc

    candidates = payload.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini returned no candidates.")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(str(p.get("text", "")) for p in parts).strip()
    if not text:
        raise RuntimeError("Gemini returned an empty lyric response.")
    return text


def _offline_bars(keywords: list[str], style: str, mood: str, bar_count: int) -> str:
    kws = keywords or ["rocket", "midnight", "stage", "coast"]
    k1 = kws[0]
    k2 = kws[1] if len(kws) > 1 else "spotlight"
    k3 = kws[2] if len(kws) > 2 else "frequency"
    k4 = kws[3] if len(kws) > 3 else "motion"

    opt1 = [
        f"Headphones tight when the {k1} hits the floor",
        f"Came from the {k2}, now we kickin' down the door",
        f"Locked in the pocket with the {k3} turned up high",
        f"Every single bar got that {k4} in the sky",
        "No wasted breath, yeah the cadence stay clean",
        "Counting four beats 'til I step in the scene",
        "Built from the ground, never foldin' on the mic",
        "Sound Rocket launchin' every time the drums strike",
    ][: max(4, min(8, bar_count))]

    opt2 = [
        f"Dark chords swell like a curtain on the {k2}",
        f"Heavy 808 slide, feel the tremor in the {k1}",
        f"Double-time snap when the {k3} starts to bend",
        "Start with one spark, take it straight to the end",
        "Zero static in the booth, just the rhythm and the breath",
        "Turn the pressure into gold, leave the noise on the shelf",
    ][: max(4, min(8, bar_count))]

    opt3 = [
        f"Yeah we lift off — {k1} in the night",
        f"{k2} glowing, keep the vision in sight",
        f"Catch that {k3}, ride the {k4} till it breaks",
        "One shot in the booth, watch the whole room shake",
    ]

    return (
        f"*Offline Studio Helper ({style} · {mood}) — add `GEMINI_API_KEY` for live custom AI bars.*\n\n"
        "### Option 1 — Tight Pocket\n" + "\n".join(opt1) + "\n\n"
        "### Option 2 — Multisyllabic Flex\n" + "\n".join(opt2) + "\n\n"
        "### Option 3 — Anthem / Hook Angle\n" + "\n".join(opt3)
    )


def _offline_finish_bar(setup_line: str, style: str) -> str:
    line = setup_line.strip() or "Stepped in the booth with the 808 knocking"
    syls = count_syllables_rough(line)
    return (
        f"*Offline Studio Helper ({style} · ~{syls} syllables) — add `GEMINI_API_KEY` for live AI continuations.*\n\n"
        "### Continuation 1\n"
        f"{line}\n"
        "Locked on the tempo, now the whole floor is rocking\n"
        "*Rhyme pocket:* Matches your cadence with a clean end-bar snap.\n\n"
        "### Continuation 2\n"
        f"{line}\n"
        "No second-guessing when the red light is talking\n"
        "*Rhyme pocket:* Slant vowel bend for a gritty conversational delivery.\n\n"
        "### Continuation 3\n"
        f"{line}\n"
        "Sound Rocket climbing, every doubt left behind us\n"
        "*Rhyme pocket:* Widescreen hook turn for a chorus drop."
    )


def _offline_polish_draft(draft_text: str, style: str) -> str:
    raw_lines = [ln.strip() for ln in (draft_text or "").splitlines() if ln.strip()]
    if not raw_lines:
        raw_lines = ["Late night coast run, speakers on max", "Writing every bar till the whole room reacts"]
    tight = raw_lines[:8]
    flip = [f"{ln} — locked on the snare" if idx % 2 == 0 else ln for idx, ln in enumerate(tight)]
    return (
        f"*Offline Studio Helper ({style}) — add `GEMINI_API_KEY` for live Gemini flow polishing.*\n\n"
        "### Option 1 — Tightened Original\n" + "\n".join(tight) + "\n\n"
        "### Option 2 — Studio Flip\n" + "\n".join(flip)
    )


_OFFLINE_RHYME_FAMILIES: dict[str, tuple[list[str], list[str]]] = {
    "a": (["stage", "page", "cage", "wave", "blade", "frame", "flame", "name"],
          ["center stage", "turn the page", "neon haze", "break the cage", "heavy bass", "outer space"]),
    "e": (["beat", "heat", "street", "peak", "speak", "deep", "clean", "scene"],
          ["concrete heat", "no retreat", "frequency", "midnight street", "crystal clean", "wider screen"]),
    "i": (["night", "light", "flight", "mic", "strike", "sky", "high", "rise"],
          ["take flight", "red light", "midnight sky", "built to rise", "sound strike", "hold the mic"]),
    "o": (["flow", "coast", "glow", "gold", "cold", "stone", "zone", "throne"],
          ["lock the zone", "carved in stone", "midnight coast", "pure gold", "own the throne", "overtone"]),
    "u": (["booth", "truth", "proof", "move", "groove", "tune", "moon", "boom"],
          ["in the booth", "living proof", "heavy groove", "raise the roof", "sonic boom", "midnight moon"]),
}


def _offline_rhyme_bank(word: str, style: str) -> str:
    cleaned = (word or "rocket").strip()
    vowels = re.findall(r"[aeiou]", cleaned.lower())
    family_key = vowels[-1] if vowels else "o"
    singles, multis = _OFFLINE_RHYME_FAMILIES.get(family_key, _OFFLINE_RHYME_FAMILIES["o"])
    return (
        f"*Offline Rhyme Helper for \"{cleaned}\" ({style}) — add `GEMINI_API_KEY` for custom AI rhymes.*\n\n"
        "### 1. Punchy Perfect & Near Rhymes\n"
        + ", ".join(singles)
        + "\n\n### 2. Multi-Syllable / Mosaic Rhymes\n"
        + ", ".join(multis)
        + "\n\n### 3. 2 Quick Starter Couplets\n"
        f"Put the {cleaned} on the track when the drums drop low\n"
        f"Ride the {multis[0]} straight into the glow\n\n"
        f"Every syllable locked to the {singles[0]} in the room\n"
        f"From a whisper to a roar with a {multis[-1]}"
    )


def extract_clean_bars(ai_output: str, option_index: int = 1) -> str:
    """Extract a specific option block from AI output cleanly for the teleprompter."""
    text = (ai_output or "").strip()
    if not text:
        return ""
    sections = re.split(r"(?m)^###\s+.*$", text)
    option_blocks = [s.strip() for s in sections[1:] if s.strip()]
    if option_blocks:
        idx = max(0, min(len(option_blocks) - 1, option_index - 1))
        lines = [
            ln.strip()
            for ln in option_blocks[idx].splitlines()
            if ln.strip() and not ln.strip().startswith("*")
        ]
        return "\n".join(lines)
    lines = [
        ln.strip()
        for ln in text.splitlines()
        if ln.strip() and not ln.strip().startswith("*") and not ln.strip().startswith("#")
    ]
    return "\n".join(lines)


def generate_bars(
    *,
    keywords: list[str],
    style: str,
    mood: str,
    bar_count: int = 8,
    api_key: str | None = None,
) -> dict[str, Any]:
    key = resolve_gemini_api_key(api_key)
    model = resolve_gemini_model()
    prompt = build_bars_prompt(keywords=keywords, style=style, mood=mood, bar_count=bar_count)
    if not key:
        return {"mode": "offline", "model": "offline-helper", "text": _offline_bars(keywords, style, mood, bar_count), "prompt": prompt}
    text = _call_gemini_text(prompt, api_key=key, model=model)
    return {"mode": "live", "model": model, "text": text, "prompt": prompt}


def finish_bar(
    *,
    setup_line: str,
    style: str,
    keywords: list[str] | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    key = resolve_gemini_api_key(api_key)
    model = resolve_gemini_model()
    prompt = build_finish_bar_prompt(setup_line=setup_line, style=style, keywords=keywords)
    if not key:
        return {"mode": "offline", "model": "offline-helper", "text": _offline_finish_bar(setup_line, style), "prompt": prompt}
    text = _call_gemini_text(prompt, api_key=key, model=model)
    return {"mode": "live", "model": model, "text": text, "prompt": prompt}


def generate_rhyme_bank(
    *,
    word: str,
    style: str,
    api_key: str | None = None,
) -> dict[str, Any]:
    key = resolve_gemini_api_key(api_key)
    model = resolve_gemini_model()
    prompt = build_rhyme_bank_prompt(word=word, style=style)
    if not key:
        return {"mode": "offline", "model": "offline-helper", "text": _offline_rhyme_bank(word, style), "prompt": prompt}
    text = _call_gemini_text(prompt, api_key=key, model=model)
    return {"mode": "live", "model": model, "text": text, "prompt": prompt}


def polish_draft(
    *,
    draft_text: str,
    style: str,
    mood: str,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Tighten a rough freestyle/notes draft while preserving the artist's voice."""
    key = resolve_gemini_api_key(api_key)
    model = resolve_gemini_model()
    prompt = build_polish_draft_prompt(draft_text=draft_text, style=style, mood=mood)
    if not key:
        return {"mode": "offline", "model": "offline-helper", "text": _offline_polish_draft(draft_text, style), "prompt": prompt}
    text = _call_gemini_text(prompt, api_key=key, model=model)
    return {"mode": "live", "model": model, "text": text, "prompt": prompt}
