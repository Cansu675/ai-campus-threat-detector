"""Ardisik kare dogrulama mantigi (bkz. README "Onerilen sistem akisi"
adim 3): bir tespitin tek karede degil, ~100-150 ms'lik bir pencerede
(kamera FPS'ine bagli 3-5 ardisik karede) gorulmesi istenir.

Bu modul, takip algoritmasindan (ByteTrack) bagimsizdir: sadece her
karede gorulen (track_id, sinif) ucluleri verilir, hangi takip
kutuphanesinin kullanildigi onemli degildir. Gercek ByteTrack takibi
icin bkz. src/tracking/track.py (Ultralytics'in gomulu bytetrack.yaml
entegrasyonunu kullanir).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TrackedDetection:
    track_id: int
    class_id: int
    class_name: str


@dataclass(frozen=True)
class ConfirmedEvent:
    track_id: int
    class_id: int
    class_name: str
    frame_index: int
    consecutive_frames: int


class TemporalVerifier:
    """Her track_id icin ardisik gorulme sayacini tutar; sayac
    `required_frames`'e ulastiginda o track_id icin BIR KEZ dogrulanmis
    olay uretir. Track_id bir karede gorulmezse sayaci sifirlanir."""

    def __init__(
        self,
        min_consecutive_frames: int,
        max_consecutive_frames: int,
        window_ms: float,
        fps: float,
    ) -> None:
        if min_consecutive_frames < 1:
            raise ValueError("min_consecutive_frames en az 1 olmalidir")
        if max_consecutive_frames < min_consecutive_frames:
            raise ValueError("max_consecutive_frames, min_consecutive_frames'den kucuk olamaz")
        if fps <= 0:
            raise ValueError("fps pozitif olmalidir")

        frames_in_window = round(window_ms / 1000 * fps)
        self.required_frames = min(
            max(frames_in_window, min_consecutive_frames), max_consecutive_frames
        )

        self._streaks: dict[int, int] = {}
        self._confirmed: set[int] = set()
        self._frame_index = 0

    def update(self, tracks: list[TrackedDetection]) -> list[ConfirmedEvent]:
        self._frame_index += 1
        active_ids = {t.track_id for t in tracks}

        for stale_id in set(self._streaks) - active_ids:
            del self._streaks[stale_id]
            self._confirmed.discard(stale_id)

        events: list[ConfirmedEvent] = []
        for track in tracks:
            streak = self._streaks.get(track.track_id, 0) + 1
            self._streaks[track.track_id] = streak

            if streak >= self.required_frames and track.track_id not in self._confirmed:
                self._confirmed.add(track.track_id)
                events.append(
                    ConfirmedEvent(
                        track_id=track.track_id,
                        class_id=track.class_id,
                        class_name=track.class_name,
                        frame_index=self._frame_index,
                        consecutive_frames=streak,
                    )
                )

        return events
