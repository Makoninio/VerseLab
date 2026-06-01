import re
from typing import Dict, Any, List, Optional, Tuple
from collections import defaultdict

try:
    import pronouncing
    _HAS_PRONOUNCING = True
except ImportError:
    _HAS_PRONOUNCING = False


def _get_phoneme_ending(word: str, n_phones: int = 3) -> Optional[str]:
    word = re.sub(r"[^a-zA-Z']", "", word).lower()
    if not word or not _HAS_PRONOUNCING:
        return None
    phones_list = pronouncing.phones_for_word(word)
    if not phones_list:
        return None
    phones = phones_list[0].split()
    # Take last n stressed vowels + consonants as rhyme key
    vowel_indices = [i for i, p in enumerate(phones) if any(c.isdigit() for c in p)]
    if not vowel_indices:
        return None
    start = vowel_indices[-1]
    ending = " ".join(phones[start:])
    return ending


def _ending_similarity(a: Optional[str], b: Optional[str]) -> float:
    if a is None or b is None:
        return 0.0
    a_parts = a.split()
    b_parts = b.split()
    if a_parts == b_parts:
        return 1.0
    # Partial match on last 2 phonemes
    if len(a_parts) >= 2 and len(b_parts) >= 2 and a_parts[-2:] == b_parts[-2:]:
        return 0.8
    if a_parts[-1] == b_parts[-1]:
        return 0.6
    return 0.0


def _extract_last_word(line: str) -> str:
    words = re.findall(r"\b[a-zA-Z']+\b", line)
    return words[-1].lower() if words else ""


def _cluster_rhymes(
    end_words: List[Tuple[int, str]]
) -> Dict[str, List[str]]:
    phoneme_endings = {word: _get_phoneme_ending(word) for _, word in end_words}
    groups: Dict[str, List[str]] = {}
    word_to_group: Dict[str, str] = {}
    group_counter = 0
    group_labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for bar_num, word in end_words:
        if word in word_to_group:
            continue
        ending = phoneme_endings.get(word)
        matched_group = None

        for label, members in groups.items():
            ref_word = members[0]
            ref_ending = phoneme_endings.get(ref_word)
            sim = _ending_similarity(ending, ref_ending)
            if sim >= 0.6:
                matched_group = label
                break

        if matched_group:
            groups[matched_group].append(word)
            word_to_group[word] = matched_group
        else:
            if group_counter < len(group_labels):
                label = group_labels[group_counter]
            else:
                label = f"G{group_counter}"
            groups[label] = [word]
            word_to_group[word] = label
            group_counter += 1

    return groups


def analyze_rhymes(lyrics: List[Dict[str, Any]]) -> Dict[str, Any]:
    end_words: List[Tuple[int, str]] = []
    bar_end_words: Dict[int, str] = {}

    for bar in lyrics:
        text = bar.get("text", "")
        bar_num = bar.get("bar_number", 0)
        word = _extract_last_word(text)
        if word:
            end_words.append((bar_num, word))
            bar_end_words[bar_num] = word

    rhyme_groups = _cluster_rhymes(end_words)

    # Count rhyme density: fraction of bars that share a group with another bar
    group_counts = {label: len(members) for label, members in rhyme_groups.items()}
    rhyming_words = sum(1 for label, members in rhyme_groups.items() if len(members) > 1
                        for _ in members)
    rhyme_density = rhyming_words / len(end_words) if end_words else 0.0

    # Detect internal rhymes within each bar
    internal_rhymes = _detect_internal_rhymes(lyrics, rhyme_groups)

    # Build bar_to_rhyme_group mapping
    word_to_group = {word: label for label, words in rhyme_groups.items() for word in words}
    bar_rhyme_groups = {
        bar_num: word_to_group.get(word, "?")
        for bar_num, word in bar_end_words.items()
    }

    return {
        "rhyme_groups": rhyme_groups,
        "bar_rhyme_groups": bar_rhyme_groups,
        "rhyme_density": round(rhyme_density, 3),
        "internal_rhymes": internal_rhymes,
    }


def _detect_internal_rhymes(
    lyrics: List[Dict[str, Any]],
    existing_groups: Dict[str, List[str]],
) -> List[Dict[str, Any]]:
    internal = []
    word_to_group = {word: label for label, words in existing_groups.items() for word in words}
    group_counter = len(existing_groups)
    group_labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for bar in lyrics:
        text = bar.get("text", "")
        bar_num = bar.get("bar_number", 0)
        words = re.findall(r"\b[a-zA-Z']+\b", text.lower())
        if len(words) < 3:
            continue

        word_endings = {w: _get_phoneme_ending(w) for w in set(words[:-1])}
        seen: Dict[str, List[str]] = defaultdict(list)

        for w in words[:-1]:
            ending = word_endings.get(w)
            if ending:
                seen[ending].append(w)

        for ending, matched_words in seen.items():
            if len(matched_words) >= 2:
                unique = list(dict.fromkeys(matched_words))
                if len(unique) >= 2:
                    group = word_to_group.get(unique[0])
                    if not group:
                        if group_counter < len(group_labels):
                            group = group_labels[group_counter]
                        else:
                            group = f"G{group_counter}"
                        group_counter += 1
                    internal.append({
                        "bar_number": bar_num,
                        "words": unique,
                        "rhyme_group": group,
                    })
                    break

    return internal
