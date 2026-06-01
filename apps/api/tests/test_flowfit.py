from app.services.flowfit_service import calculate_flowfit_score


SAMPLE_LYRICS = [
    {"bar_number": 1, "text": "I been running through the city with my mind on smoke"},
    {"bar_number": 2, "text": "Phone buzzing but I never let the line go cold"},
    {"bar_number": 3, "text": "Moving with intention, got a vision that I hold"},
    {"bar_number": 4, "text": "Every chapter of this story getting harder to be told"},
]


def test_flowfit_returns_score():
    result = calculate_flowfit_score(SAMPLE_LYRICS, bpm=140, section_type="verse", flow_mode="standard")
    assert "overall_score" in result
    assert 0 <= result["overall_score"] <= 100


def test_flowfit_bar_scores_match_input():
    result = calculate_flowfit_score(SAMPLE_LYRICS, bpm=140, section_type="verse", flow_mode="standard")
    assert len(result["bar_scores"]) == len(SAMPLE_LYRICS)


def test_flowfit_global_feedback():
    result = calculate_flowfit_score(SAMPLE_LYRICS, bpm=140, section_type="verse", flow_mode="standard")
    assert isinstance(result["global_feedback"], list)
    assert len(result["global_feedback"]) > 0


def test_flowfit_hook_section():
    hook = [
        {"bar_number": 1, "text": "I keep rising"},
        {"bar_number": 2, "text": "Never stopping"},
        {"bar_number": 3, "text": "I keep rising"},
        {"bar_number": 4, "text": "Never stopping"},
    ]
    result = calculate_flowfit_score(hook, bpm=120, section_type="hook", flow_mode="standard")
    assert result["overall_score"] > 0


def test_flowfit_crowded_line_detected():
    crowded = [
        {"bar_number": 1, "text": "supercalifragilisticexpialidocious overflowing with syllables and words today"},
    ]
    result = calculate_flowfit_score(crowded, bpm=90, section_type="verse", flow_mode="slow")
    bar = result["bar_scores"][0]
    assert bar["density"] in ("crowded", "heavy")


def test_flowfit_empty():
    result = calculate_flowfit_score([], bpm=120, section_type="verse", flow_mode="standard")
    assert result["overall_score"] == 0.0
