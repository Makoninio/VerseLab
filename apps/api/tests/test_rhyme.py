from app.services.rhyme_analysis_service import analyze_rhymes


def test_basic_rhyme_detection():
    bars = [
        {"bar_number": 1, "text": "I been moving through the smoke"},
        {"bar_number": 2, "text": "Never left the spirit broke"},
        {"bar_number": 3, "text": "Running fast and feeling bold"},
        {"bar_number": 4, "text": "Pockets heavy, heart of gold"},
    ]
    result = analyze_rhymes(bars)
    assert "rhyme_groups" in result
    assert "rhyme_density" in result
    assert 0.0 <= result["rhyme_density"] <= 1.0


def test_rhyme_density_structure():
    bars = [
        {"bar_number": 1, "text": "sky"},
        {"bar_number": 2, "text": "high"},
        {"bar_number": 3, "text": "fly"},
    ]
    result = analyze_rhymes(bars)
    assert result["rhyme_density"] > 0.5


def test_no_rhymes():
    bars = [
        {"bar_number": 1, "text": "orange"},
        {"bar_number": 2, "text": "purple"},
        {"bar_number": 3, "text": "silver"},
    ]
    result = analyze_rhymes(bars)
    assert "rhyme_groups" in result
