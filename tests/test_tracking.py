"""src/tracking/verifier.py icin birim testleri."""
import pytest

from src.tracking.verifier import TemporalVerifier, TrackedDetection


def make_verifier(min_frames=3, max_frames=5, window_ms=150, fps=30):
    return TemporalVerifier(
        min_consecutive_frames=min_frames,
        max_consecutive_frames=max_frames,
        window_ms=window_ms,
        fps=fps,
    )


def test_required_frames_clamped_between_min_and_max():
    assert make_verifier(fps=30, window_ms=150).required_frames == 4  # round(4.5)
    assert make_verifier(fps=10, window_ms=150).required_frames == 3  # round(1.5)=2 -> min 3
    assert make_verifier(fps=60, window_ms=150).required_frames == 5  # round(9) -> max 5


def test_no_event_before_required_consecutive_frames():
    verifier = make_verifier(min_frames=3, max_frames=3, window_ms=0, fps=30)
    # required_frames = 3 (window_ms=0 -> clamp to min)
    det = TrackedDetection(track_id=1, class_id=0, class_name="firearm")

    events = verifier.update([det])
    events += verifier.update([det])
    assert events == []


def test_event_fires_once_after_required_consecutive_frames():
    verifier = make_verifier(min_frames=3, max_frames=3, window_ms=0, fps=30)
    det = TrackedDetection(track_id=1, class_id=0, class_name="firearm")

    events = []
    for _ in range(5):
        events += verifier.update([det])

    assert len(events) == 1
    event = events[0]
    assert event.track_id == 1
    assert event.class_name == "firearm"
    assert event.consecutive_frames == 3


def test_streak_resets_when_track_disappears():
    verifier = make_verifier(min_frames=3, max_frames=3, window_ms=0, fps=30)
    det = TrackedDetection(track_id=1, class_id=0, class_name="knife")

    verifier.update([det])
    verifier.update([det])
    verifier.update([])  # track kayboldu, sayac sifirlanmali
    events = verifier.update([det]) + verifier.update([det])
    assert events == []  # sadece 2 ardisik kare, henuz 3'e ulasmadi

    events = verifier.update([det])
    assert len(events) == 1


def test_independent_tracks_confirmed_separately():
    verifier = make_verifier(min_frames=2, max_frames=2, window_ms=0, fps=30)
    det_a = TrackedDetection(track_id=1, class_id=0, class_name="firearm")
    det_b = TrackedDetection(track_id=2, class_id=1, class_name="knife")

    events = verifier.update([det_a])
    assert events == []

    events = verifier.update([det_a, det_b])
    assert len(events) == 1
    assert events[0].track_id == 1

    events = verifier.update([det_b])
    assert len(events) == 1
    assert events[0].track_id == 2


def test_invalid_config_raises():
    with pytest.raises(ValueError):
        make_verifier(min_frames=5, max_frames=3)
    with pytest.raises(ValueError):
        make_verifier(min_frames=0)
    with pytest.raises(ValueError):
        TemporalVerifier(min_consecutive_frames=1, max_consecutive_frames=1, window_ms=100, fps=0)
