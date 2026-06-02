import json
from typing import List, Optional, Dict, Any

import httpx

from app.config import settings

MOCK_VERSE = {
    "section_type": "verse",
    "title": "Generated Verse",
    "lyrics": [
        {"bar_number": 1, "text": "Moving through the city with purpose in my stride", "syllable_count": 13, "rhyme_group": "A"},
        {"bar_number": 2, "text": "Every door I knock on, something opens up inside", "syllable_count": 14, "rhyme_group": "A"},
        {"bar_number": 3, "text": "Been building from the basement, never waiting for a sign", "syllable_count": 14, "rhyme_group": "B"},
        {"bar_number": 4, "text": "The ones who doubted early now they standing in the line", "syllable_count": 14, "rhyme_group": "B"},
        {"bar_number": 5, "text": "I move in silence, let the actions do the talking", "syllable_count": 12, "rhyme_group": "C"},
        {"bar_number": 6, "text": "Nights alone in the studio, late-night brainstorming", "syllable_count": 13, "rhyme_group": "C"},
        {"bar_number": 7, "text": "Never let them see me sweat or catch me second-guessing", "syllable_count": 14, "rhyme_group": "D"},
        {"bar_number": 8, "text": "Every setback is a lesson, every loss a blessing", "syllable_count": 13, "rhyme_group": "D"},
    ],
    "notes": [
        "Bars 1-4 establish theme with a confident, reflective tone.",
        "Bars 5-8 shift to a more internal, focused perspective.",
    ],
    "performance_suggestions": [
        "Use a steady cadence — this works well over mid-tempo beats.",
        "Emphasize the last word of each bar for rhyme impact.",
    ],
}

MOCK_HOOK = {
    "hooks": [
        {
            "title": "Hook Option 1",
            "type": "melodic",
            "lyrics": [
                {"bar_number": 1, "text": "I keep rising, never stopping", "syllable_count": 8, "rhyme_group": "A"},
                {"bar_number": 2, "text": "Every day the clock keeps dropping", "syllable_count": 9, "rhyme_group": "A"},
                {"bar_number": 3, "text": "I keep rising", "syllable_count": 4, "rhyme_group": "A"},
                {"bar_number": 4, "text": "Never stopping", "syllable_count": 4, "rhyme_group": "A"},
            ],
            "why_it_works": "Simple repetition with melodic phrasing makes this easy to remember.",
            "performance_suggestions": ["Sing bars 1-2, speak bars 3-4 for contrast."],
        },
        {
            "title": "Hook Option 2",
            "type": "chant",
            "lyrics": [
                {"bar_number": 1, "text": "We don't stop, we don't stop", "syllable_count": 6, "rhyme_group": "A"},
                {"bar_number": 2, "text": "From the bottom to the top", "syllable_count": 6, "rhyme_group": "A"},
                {"bar_number": 3, "text": "We don't stop, we don't stop", "syllable_count": 6, "rhyme_group": "A"},
                {"bar_number": 4, "text": "Never gonna drop", "syllable_count": 5, "rhyme_group": "A"},
            ],
            "why_it_works": "Crowd-ready chant hook with natural call-and-response energy.",
            "performance_suggestions": ["Deliver with crowd energy. Works well live."],
        },
    ]
}


def _build_generate_prompt(
    section_type: str,
    genre: str,
    subgenre: Optional[str],
    mood: List[str],
    bpm: float,
    key: Optional[str],
    theme: Optional[str],
    line_count: int,
    explicit_allowed: bool,
    instructions: Optional[str],
) -> str:
    mood_str = ", ".join(mood) if mood else "neutral"
    return f"""You are an expert songwriting assistant for independent music creators.

Generate a {line_count}-bar {section_type} for a {genre} song.

Project context:
- Subgenre: {subgenre or genre}
- Mood: {mood_str}
- BPM: {bpm}
- Key: {key or "not specified"}
- Theme: {theme or "artist's journey, resilience, authenticity"}
- Explicit content allowed: {explicit_allowed}
{f"- Additional instructions: {instructions}" if instructions else ""}

Rules:
- Do NOT imitate any specific living artist.
- Preserve originality and authentic voice.
- Make lyrics performable and natural to speak.
- Use internal rhymes where appropriate.
- Return ONLY valid JSON matching this exact schema:

{{
  "section_type": "{section_type}",
  "title": "string",
  "lyrics": [
    {{
      "bar_number": 1,
      "text": "string",
      "syllable_count": 12,
      "rhyme_group": "A"
    }}
  ],
  "notes": ["string"],
  "performance_suggestions": ["string"]
}}"""


def _build_rewrite_prompt(
    lyrics_text: str,
    section_type: str,
    genre: str,
    mood: List[str],
    bpm: float,
    instructions: Optional[str],
    explicit_allowed: bool,
) -> str:
    mood_str = ", ".join(mood) if mood else "neutral"
    return f"""You are helping an artist improve their own lyrics.

Rewrite the lyrics below while preserving the artist's core meaning and voice.

Goals:
- Improve flow and rhyme density
- Make the section fit {bpm} BPM
- Keep emotional tone: {mood_str}
- Genre: {genre}
- Section type: {section_type}
{f"- Instructions: {instructions}" if instructions else ""}
- Explicit content allowed: {explicit_allowed}

Original lyrics:
{lyrics_text}

Return ONLY valid JSON matching this exact schema:
{{
  "section_type": "{section_type}",
  "title": "Rewrite",
  "lyrics": [
    {{
      "bar_number": 1,
      "text": "string",
      "syllable_count": 12,
      "rhyme_group": "A"
    }}
  ],
  "notes": ["string explaining major changes"],
  "performance_suggestions": ["string"]
}}

Do NOT imitate any specific living artist. Return ONLY valid JSON."""


def _build_hook_prompt(
    genre: str,
    mood: List[str],
    bpm: float,
    theme: Optional[str],
    verse_summary: Optional[str],
) -> str:
    mood_str = ", ".join(mood) if mood else "neutral"
    return f"""Generate 5 hook options for this song.

Context:
- Genre: {genre}
- Mood: {mood_str}
- BPM: {bpm}
- Theme: {theme or "resilience and authenticity"}
- Verse summary: {verse_summary or "artist reflecting on their journey"}

Each hook should be catchy, easy to repeat, and use fewer words than a verse.

Return ONLY valid JSON matching this exact schema:
{{
  "hooks": [
    {{
      "title": "Hook Option 1",
      "type": "melodic|chant|aggressive|emotional",
      "lyrics": [
        {{
          "bar_number": 1,
          "text": "string",
          "syllable_count": 8,
          "rhyme_group": "A"
        }}
      ],
      "why_it_works": "string",
      "performance_suggestions": ["string"]
    }}
  ]
}}"""


def _extract_json_object(content: str) -> Dict[str, Any]:
    text = content.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return json.loads(text)


def _call_gemini(prompt: str) -> Dict[str, Any]:
    response = httpx.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{settings.google_model}:generateContent",
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": settings.google_api_key,
        },
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.85,
                "responseMimeType": "application/json",
            },
        },
        timeout=60.0,
    )
    response.raise_for_status()
    data = response.json()
    content = data["candidates"][0]["content"]["parts"][0]["text"]
    return _extract_json_object(content)


def generate_lyrics(
    section_type: str,
    genre: str,
    subgenre: Optional[str],
    mood: List[str],
    bpm: float,
    key: Optional[str],
    theme: Optional[str],
    line_count: int = 16,
    explicit_allowed: bool = False,
    instructions: Optional[str] = None,
) -> Dict[str, Any]:
    if settings.use_mock_ai:
        if section_type == "hook":
            return MOCK_HOOK["hooks"][0]
        mock = dict(MOCK_VERSE)
        mock["section_type"] = section_type
        return mock

    prompt = _build_generate_prompt(
        section_type, genre, subgenre, mood, bpm, key,
        theme, line_count, explicit_allowed, instructions
    )
    return _call_gemini(prompt)


def rewrite_lyrics(
    lyrics: List[Dict[str, Any]],
    section_type: str,
    genre: str,
    mood: List[str],
    bpm: float,
    instructions: Optional[str] = None,
    explicit_allowed: bool = False,
) -> Dict[str, Any]:
    if settings.use_mock_ai:
        mock = dict(MOCK_VERSE)
        mock["section_type"] = section_type
        mock["title"] = "Rewritten Section"
        mock["notes"] = ["Improved rhyme density and internal flow.", "Maintained original emotional tone."]
        return mock

    lyrics_text = "\n".join(f"Bar {b['bar_number']}: {b['text']}" for b in lyrics)
    prompt = _build_rewrite_prompt(
        lyrics_text, section_type, genre, mood, bpm, instructions, explicit_allowed
    )
    return _call_gemini(prompt)


def generate_hook_options(
    genre: str,
    mood: List[str],
    bpm: float,
    theme: Optional[str] = None,
    verse_summary: Optional[str] = None,
) -> Dict[str, Any]:
    if settings.use_mock_ai:
        return MOCK_HOOK

    prompt = _build_hook_prompt(genre, mood, bpm, theme, verse_summary)
    return _call_gemini(prompt)
