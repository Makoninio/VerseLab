import re
from typing import Dict, Any, List, Tuple

try:
    import pronouncing
    _HAS_PRONOUNCING = True
except ImportError:
    _HAS_PRONOUNCING = False


def count_syllables_heuristic(word: str) -> int:
    word = word.lower().strip("'")
    if not word:
        return 0
    # Remove trailing silent e
    word = re.sub(r"(?<=[aeiou])e$", "", word)
    vowel_groups = re.findall(r"[aeiouy]+", word)
    count = len(vowel_groups)
    return max(1, count)


def count_syllables_word(word: str) -> Tuple[int, bool]:
    word = re.sub(r"[^a-zA-Z']", "", word).lower()
    if not word:
        return 0, True

    if _HAS_PRONOUNCING:
        phones = pronouncing.phones_for_word(word)
        if phones:
            count = pronouncing.syllable_count(phones[0])
            return count, True

    return count_syllables_heuristic(word), False


def estimate_syllables_line(line: str) -> Dict[str, Any]:
    words = re.findall(r"\b[a-zA-Z']+\b", line)
    total = 0
    confidence_hits = 0

    for word in words:
        count, from_dict = count_syllables_word(word)
        total += count
        if from_dict:
            confidence_hits += 1

    confidence = (confidence_hits / len(words)) if words else 1.0

    return {
        "line": line,
        "estimated_syllables": total,
        "confidence": round(confidence, 2),
    }


def estimate_syllables_section(lyrics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    results = []
    for bar in lyrics:
        text = bar.get("text", "")
        analysis = estimate_syllables_line(text)
        results.append({
            "bar_number": bar.get("bar_number", 0),
            "line": text,
            "estimated_syllables": analysis["estimated_syllables"],
            "confidence": analysis["confidence"],
        })
    return results
