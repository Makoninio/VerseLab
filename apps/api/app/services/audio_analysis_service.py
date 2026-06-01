import numpy as np
from typing import Dict, Any, List

# librosa is imported lazily to avoid slow startup time
def _load_librosa():
    import librosa
    return librosa


def analyze_audio(file_path: str) -> Dict[str, Any]:
    librosa = _load_librosa()

    y, sr = librosa.load(file_path, sr=None, mono=True)
    duration = float(librosa.get_duration(y=y, sr=sr))

    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    bpm = float(tempo) if not isinstance(tempo, np.ndarray) else float(tempo[0])
    beat_times = librosa.frames_to_time(beat_frames, sr=sr).tolist()

    # Rough downbeat estimation: every 4th beat
    downbeat_times = beat_times[::4]

    # Energy curve: RMS energy sampled every 5 seconds
    hop_length = 512
    rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length)
    step = max(1, int(5.0 * sr / hop_length))
    energy_curve = [
        {"time": round(float(t), 2), "energy": round(float(e), 4)}
        for t, e in zip(times[::step], rms[::step])
    ]

    # Key estimation using chroma
    estimated_key = _estimate_key(y, sr, librosa)

    # Section detection based on energy envelope
    suggested_sections = _suggest_sections(energy_curve, duration)

    return {
        "bpm": round(bpm, 1),
        "estimated_key": estimated_key,
        "duration_seconds": round(duration, 2),
        "beat_timestamps": [round(t, 3) for t in beat_times[:200]],  # cap at 200
        "downbeat_estimates": [round(t, 3) for t in downbeat_times[:50]],
        "energy_curve": energy_curve,
        "suggested_sections": suggested_sections,
    }


_KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_MINOR_TEMPLATE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_MAJOR_TEMPLATE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])


def _estimate_key(y, sr, librosa) -> str:
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = chroma.mean(axis=1)

    best_score = -np.inf
    best_key = "C major"

    major_profile = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    minor_profile = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

    for i, key_name in enumerate(_KEYS):
        rotated_major = np.roll(major_profile, i)
        rotated_minor = np.roll(minor_profile, i)

        score_major = float(np.corrcoef(chroma_mean, rotated_major)[0, 1])
        score_minor = float(np.corrcoef(chroma_mean, rotated_minor)[0, 1])

        if score_major > best_score:
            best_score = score_major
            best_key = f"{key_name} major"
        if score_minor > best_score:
            best_score = score_minor
            best_key = f"{key_name} minor"

    return best_key


def _suggest_sections(energy_curve: List[Dict], duration: float) -> List[Dict[str, Any]]:
    if not energy_curve or duration < 10:
        return [{"label": "song", "start": 0.0, "end": round(duration, 2)}]

    sections = []
    intro_end = min(duration * 0.10, 16.0)
    outro_start = max(duration * 0.85, duration - 20.0)

    sections.append({"label": "intro", "start": 0.0, "end": round(intro_end, 2)})

    main_duration = outro_start - intro_end
    # Approximate verse/hook structure
    if main_duration > 60:
        hook_1_start = intro_end
        hook_1_end = intro_end + main_duration * 0.18
        verse_1_end = hook_1_end + main_duration * 0.25
        hook_2_end = verse_1_end + main_duration * 0.18
        verse_2_end = hook_2_end + main_duration * 0.25
        hook_3_end = outro_start

        sections += [
            {"label": "hook", "start": round(hook_1_start, 2), "end": round(hook_1_end, 2)},
            {"label": "verse", "start": round(hook_1_end, 2), "end": round(verse_1_end, 2)},
            {"label": "hook", "start": round(verse_1_end, 2), "end": round(hook_2_end, 2)},
            {"label": "verse", "start": round(hook_2_end, 2), "end": round(verse_2_end, 2)},
            {"label": "hook", "start": round(verse_2_end, 2), "end": round(hook_3_end, 2)},
        ]
    else:
        sections.append({"label": "verse", "start": round(intro_end, 2), "end": round(outro_start, 2)})

    sections.append({"label": "outro", "start": round(outro_start, 2), "end": round(duration, 2)})
    return sections
