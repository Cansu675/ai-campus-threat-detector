"""Olay kaydi - config.yaml'daki `alert.store_routine_frames: false`
ilkesine uygun olarak SADECE src/tracking tarafindan dogrulanmis
olaylarin anindaki kare saklanir; rutin kareler diske yazilmaz (bkz.
README "Onerilen sistem akisi" adim 4-5).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

from src.alert.face_blur import blur_faces
from src.tracking.verifier import ConfirmedEvent


@dataclass(frozen=True)
class Incident:
    track_id: int
    class_name: str
    camera_id: str
    location: str
    frame_index: int
    consecutive_frames: int
    timestamp: str
    image_path: str | None

    def to_dict(self) -> dict:
        return asdict(self)


class IncidentRecorder:
    """Dogrulanmis bir ConfirmedEvent'i kamera/konum bilgisiyle
    birlestirip (istege bagli yuz bulaniklastirmasi yapilmis) bir
    Incident kaydi uretir."""

    def __init__(
        self,
        camera_id: str,
        location: str,
        output_dir: str | Path,
        blur_faces_enabled: bool = True,
    ) -> None:
        self.camera_id = camera_id
        self.location = location
        self.output_dir = Path(output_dir)
        self.blur_faces_enabled = blur_faces_enabled

    def record(self, event: ConfirmedEvent, frame: np.ndarray | None = None) -> Incident:
        image_path = None
        if frame is not None:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            safe_frame = blur_faces(frame) if self.blur_faces_enabled else frame
            filename = f"{self.camera_id}_track{event.track_id}_frame{event.frame_index}.jpg"
            full_path = self.output_dir / filename
            cv2.imwrite(str(full_path), safe_frame)
            image_path = str(full_path)

        return Incident(
            track_id=event.track_id,
            class_name=event.class_name,
            camera_id=self.camera_id,
            location=self.location,
            frame_index=event.frame_index,
            consecutive_frames=event.consecutive_frames,
            timestamp=datetime.now(timezone.utc).isoformat(),
            image_path=image_path,
        )
