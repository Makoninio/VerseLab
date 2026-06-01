import re
from typing import List


def split_lyrics_to_bars(text: str) -> List[str]:
    lines = [line.strip() for line in text.strip().splitlines()]
    return [line for line in lines if line]


def clean_line(line: str) -> str:
    return re.sub(r"\s+", " ", line.strip())


def extract_last_word(line: str) -> str:
    words = re.findall(r"\b[a-zA-Z']+\b", line)
    return words[-1].lower() if words else ""


def extract_all_words(line: str) -> List[str]:
    return re.findall(r"\b[a-zA-Z']+\b", line.lower())


def count_punctuation_pauses(line: str) -> int:
    return len(re.findall(r"[,;.!?]", line))
