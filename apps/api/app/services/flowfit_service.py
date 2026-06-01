import re
from typing import List, Dict, Any, Optional

from app.services.syllable_service import estimate_syllables_line
from app.services.rhyme_analysis_service import analyze_rhymes
from app.utils.text_processing import count_punctuation_pauses

# Syllable density targets per flow mode
DENSITY_TARGETS = {
    "slow": (6, 10),
    "standard": (10, 14),
    "double_time": (14, 22),
}

DENSITY_LABELS = {
    "slow": "sparse",
    "standard": "medium",
    "double_time": "dense",
}


def _score_syllable_density(
    syllables: int,
    flow_mode: str,
    section_type: str,
    bpm: float,
) -> float:
    lo, hi = DENSITY_TARGETS.get(flow_mode, (10, 14))

    # BPM adjustment: faster tempo allows more syllables
    bpm_factor = bpm / 120.0
    lo = lo * bpm_factor
    hi = hi * bpm_factor

    if section_type == "hook":
        lo *= 0.75
        hi *= 0.85

    if lo <= syllables <= hi:
        return 100.0
    elif syllables < lo:
        ratio = syllables / lo if lo > 0 else 0
        return max(0.0, ratio * 80)
    else:
        overage = syllables - hi
        penalty = min(overage * 6, 60)
        return max(0.0, 100 - penalty)


def _get_density_label(syllables: int, flow_mode: str, bpm: float) -> str:
    lo, hi = DENSITY_TARGETS.get(flow_mode, (10, 14))
    bpm_factor = bpm / 120.0
    lo = lo * bpm_factor
    hi = hi * bpm_factor

    if syllables < lo * 0.7:
        return "sparse"
    elif syllables < lo:
        return "light"
    elif syllables <= hi:
        return "medium" if syllables < (lo + hi) / 2 else "medium-high"
    elif syllables <= hi * 1.2:
        return "heavy"
    else:
        return "crowded"


def _score_rhyme_placement(line: str, bar_rhyme_groups: Dict, bar_number: int) -> float:
    group = bar_rhyme_groups.get(bar_number)
    if not group or group == "?":
        return 40.0
    # Base score for having a rhyme group
    return 80.0


def _score_breathability(line: str) -> float:
    pauses = count_punctuation_pauses(line)
    syllables = estimate_syllables_line(line)["estimated_syllables"]

    if syllables <= 8:
        return 95.0
    if pauses == 0 and syllables > 16:
        return 40.0
    if pauses >= 2:
        return 90.0
    if pauses == 1:
        return 75.0
    return 65.0


def _score_repetition(lines: List[str], current_line: str) -> float:
    if not lines:
        return 50.0
    line_lower = current_line.lower()
    matches = sum(1 for l in lines if l.lower() == line_lower)
    if matches > 0:
        return 95.0
    words_current = set(re.findall(r"\b[a-zA-Z]+\b", line_lower))
    best_overlap = 0.0
    for l in lines:
        words_other = set(re.findall(r"\b[a-zA-Z]+\b", l.lower()))
        if words_current and words_other:
            overlap = len(words_current & words_other) / len(words_current | words_other)
            best_overlap = max(best_overlap, overlap)
    return 40.0 + best_overlap * 55.0


def _generate_bar_suggestion(
    syllables: int,
    flow_mode: str,
    density_label: str,
    section_type: str,
    bpm: float,
    issue: Optional[str],
) -> str:
    lo, hi = DENSITY_TARGETS.get(flow_mode, (10, 14))
    if issue is None:
        return f"This line fits well for a {flow_mode.replace('_', '-')} {section_type} pocket."
    if "crowded" in density_label or "heavy" in density_label:
        cut = syllables - int(hi * bpm / 120)
        return f"Cut {cut} to {cut + 2} syllables or split this into two phrases."
    if "sparse" in density_label or "light" in density_label:
        add = int(lo * bpm / 120) - syllables
        return f"Add {add} to {add + 3} syllables or extend this phrase."
    return "Adjust syllable count to better fit the beat pocket."


def _generate_global_feedback(
    bar_scores: List[Dict[str, Any]],
    section_type: str,
    flow_mode: str,
    bpm: float,
) -> List[str]:
    feedback = []
    crowded_bars = [b["bar_number"] for b in bar_scores if b.get("density") in ("crowded", "heavy")]
    sparse_bars = [b["bar_number"] for b in bar_scores if b.get("density") in ("sparse",)]
    avg_score = sum(b["score"] for b in bar_scores) / len(bar_scores) if bar_scores else 0

    if avg_score >= 80:
        feedback.append(f"Strong {section_type} overall — the flow aligns well with the {bpm} BPM beat.")
    elif avg_score >= 65:
        feedback.append(f"Decent foundation. A few bars need tightening to lock into the {bpm} BPM pocket.")
    else:
        feedback.append(f"Several bars are working against the beat. Rework syllable density across the {section_type}.")

    if crowded_bars:
        bar_str = _format_bar_range(crowded_bars)
        feedback.append(f"Bars {bar_str} are crowded — trim syllables or add natural breaks.")

    if sparse_bars:
        bar_str = _format_bar_range(sparse_bars)
        feedback.append(f"Bars {bar_str} are too sparse. Fill more of the beat or add ad-libs.")

    if section_type == "hook":
        feedback.append("Hooks work best with fewer, more memorable syllables and strong repetition.")
    else:
        if flow_mode == "double_time":
            feedback.append(f"Double-time flow at {bpm} BPM is demanding — aim for 14-22 syllables per bar consistently.")

    return feedback


def _format_bar_range(bars: List[int]) -> str:
    if not bars:
        return ""
    if len(bars) == 1:
        return str(bars[0])
    return f"{bars[0]} to {bars[-1]}"


def calculate_flowfit_score(
    lyrics: List[Dict[str, Any]],
    bpm: float,
    section_type: str,
    flow_mode: str,
) -> Dict[str, Any]:
    if not lyrics:
        return {"overall_score": 0.0, "bar_scores": [], "global_feedback": ["No lyrics provided."]}

    lines = [bar.get("text", "") for bar in lyrics]
    rhyme_data = analyze_rhymes(lyrics)
    bar_rhyme_groups = rhyme_data.get("bar_rhyme_groups", {})

    bar_scores = []

    for bar in lyrics:
        text = bar.get("text", "")
        bar_number = bar.get("bar_number", 0)

        syl_result = estimate_syllables_line(text)
        syllables = syl_result["estimated_syllables"]

        density_label = _get_density_label(syllables, flow_mode, bpm)
        density_score = _score_syllable_density(syllables, flow_mode, section_type, bpm)
        rhyme_score = _score_rhyme_placement(text, bar_rhyme_groups, bar_number)
        breath_score = _score_breathability(text)

        if section_type == "hook":
            rep_score = _score_repetition(lines, text)
            bar_score = (
                density_score * 0.30
                + rhyme_score * 0.20
                + breath_score * 0.20
                + rep_score * 0.30
            )
        else:
            bar_score = (
                density_score * 0.45
                + rhyme_score * 0.30
                + breath_score * 0.25
            )

        # Determine issue
        issue = None
        lo, hi = DENSITY_TARGETS.get(flow_mode, (10, 14))
        bpm_factor = bpm / 120.0
        adj_hi = hi * bpm_factor
        adj_lo = lo * bpm_factor
        if syllables > adj_hi * 1.15:
            issue = f"Too many syllables for {flow_mode.replace('_', '-')} flow."
        elif syllables < adj_lo * 0.65:
            issue = f"Too few syllables — line may feel empty."

        suggestion = _generate_bar_suggestion(syllables, flow_mode, density_label, section_type, bpm, issue)

        bar_scores.append({
            "bar_number": bar_number,
            "score": round(bar_score, 1),
            "syllable_count": syllables,
            "density": density_label,
            "issue": issue,
            "suggestion": suggestion,
        })

    overall_score = sum(b["score"] for b in bar_scores) / len(bar_scores)
    global_feedback = _generate_global_feedback(bar_scores, section_type, flow_mode, bpm)

    return {
        "overall_score": round(overall_score, 1),
        "bar_scores": bar_scores,
        "global_feedback": global_feedback,
    }
