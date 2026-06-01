import json
from typing import Dict, Any, List, Optional
from datetime import datetime


def _format_lyrics_txt(sections: List[Dict[str, Any]]) -> str:
    parts = []
    for section in sections:
        section_type = section.get("section_type", "section").upper()
        title = section.get("title") or section_type
        parts.append(f"[{title}]")
        for bar in section.get("lyrics", []):
            parts.append(bar.get("text", ""))
        parts.append("")
    return "\n".join(parts)


def export_txt(project: Dict[str, Any], sections: List[Dict[str, Any]]) -> str:
    lines = [
        f"{'=' * 50}",
        f"VerseLab — Song Sheet",
        f"{'=' * 50}",
        f"",
        f"Title:   {project.get('title', 'Untitled')}",
        f"Genre:   {project.get('genre', '—')}",
        f"BPM:     {project.get('bpm', '—')}",
        f"Key:     {project.get('musical_key', '—')}",
        f"Mood:    {', '.join(project.get('mood') or [])}",
        f"",
        f"{'=' * 50}",
        f"LYRICS",
        f"{'=' * 50}",
        f"",
        _format_lyrics_txt(sections),
        f"{'=' * 50}",
        f"PERFORMANCE NOTES",
        f"{'=' * 50}",
        f"",
    ]

    for section in sections:
        notes = section.get("performance_suggestions") or []
        section_label = section.get("title") or section.get("section_type", "").upper()
        if notes:
            lines.append(f"[{section_label}]")
            for note in notes:
                lines.append(f"  • {note}")
            lines.append("")

    lines += [
        f"{'=' * 50}",
        f"AI CONTRIBUTION SUMMARY",
        f"{'=' * 50}",
        f"",
        "AI assistance was used for lyric suggestions, structure suggestions, and",
        "performance notes. Final creative decisions belong to the user.",
        f"",
        f"Exported: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        f"{'=' * 50}",
    ]

    return "\n".join(lines)


def export_json(project: Dict[str, Any], sections: List[Dict[str, Any]]) -> str:
    payload = {
        "export_format": "verselab_v1",
        "exported_at": datetime.utcnow().isoformat(),
        "project": project,
        "sections": sections,
        "ai_contribution": (
            "AI assistance was used for lyric suggestions, structure suggestions, "
            "and performance notes. Final creative decisions belong to the user."
        ),
    }
    return json.dumps(payload, indent=2, default=str)
