from app.services.syllable_service import estimate_syllables_line, estimate_syllables_section


def test_basic_syllable_count():
    result = estimate_syllables_line("hello world")
    assert result["estimated_syllables"] >= 3


def test_longer_line():
    result = estimate_syllables_line("I been running through the city with my mind on smoke")
    assert 10 <= result["estimated_syllables"] <= 18


def test_empty_line():
    result = estimate_syllables_line("")
    assert result["estimated_syllables"] == 0


def test_syllable_section():
    bars = [
        {"bar_number": 1, "text": "Hello world"},
        {"bar_number": 2, "text": "Running through the city"},
    ]
    results = estimate_syllables_section(bars)
    assert len(results) == 2
    assert results[0]["bar_number"] == 1
    assert results[1]["estimated_syllables"] >= 5
