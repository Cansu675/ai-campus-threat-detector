"""Yuz bulaniklastirma - gizlilik katmani (bkz. README "Gizlilik ve
guvenli kullanim"): olay kaydinda kullanilacak goruntulerde yuzler
taninamaz hale getirilir.

OpenCV'nin DNN tabanli YuNet yuz dedektoru (cv2.FaceDetectorYN)
kullanilir; bu surumdeki opencv-python paketi klasik Haar cascade
siniflarini (cv2.CascadeClassifier) icermedigi icin bu tercih edildi.
Kucuk (~230 KB) ONNX agirligi `scripts/download_face_model.py` ile
ayrica indirilir (bkz. DEFAULT_MODEL_PATH).

Model bulunamazsa FONKSIYON SESSIZCE BULANIKLASTIRMAYI ATLAMAZ; acik
bir hata firlatir. Gizlilik ozelligi, eksik bir bagimlilik yuzunden
sessizce devre disi kalmamalidir.
"""
from __future__ import annotations

from pathlib import Path
from typing import Protocol

import cv2
import numpy as np

from src.utils.config import PROJECT_ROOT

DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "weights" / "face_detection_yunet.onnx"


class FaceDetector(Protocol):
    def detect(self, frame: np.ndarray) -> np.ndarray | None: ...


class YuNetFaceDetector:
    """cv2.FaceDetectorYN etrafinda ince bir sarmalayici.

    Goruntu boyutu degistikce `setInputSize` otomatik guncellenir;
    `detect()` None veya her satiri [x, y, w, h, <5 nirengi noktasi>,
    skor] olan bir ndarray doner.
    """

    def __init__(self, model_path: Path = DEFAULT_MODEL_PATH) -> None:
        if not model_path.is_file():
            raise FileNotFoundError(
                f"Yuz tespiti modeli bulunamadi: '{model_path}'.\n"
                "Once calistirin: python scripts/download_face_model.py"
            )
        self._detector = cv2.FaceDetectorYN_create(str(model_path), "", (0, 0))
        self._size: tuple[int, int] | None = None

    def detect(self, frame: np.ndarray) -> np.ndarray | None:
        height, width = frame.shape[:2]
        if self._size != (width, height):
            self._detector.setInputSize((width, height))
            self._size = (width, height)
        _, faces = self._detector.detect(frame)
        return faces


_default_detector: YuNetFaceDetector | None = None


def blur_faces(
    frame: np.ndarray,
    blur_strength: int = 51,
    model_path: Path = DEFAULT_MODEL_PATH,
    detector: FaceDetector | None = None,
) -> np.ndarray:
    """Karedeki yuzleri tespit edip Gauss bulaniklastirma uygular.

    Orijinal diziyi degistirmez, bulaniklastirilmis bir kopya doner.
    `detector` yalnizca testler icin enjekte edilir; normal kullanimda
    bos birakilmalidir (gercek YuNet modeli tembel olarak yuklenir).
    """
    if detector is None:
        global _default_detector
        if _default_detector is None:
            _default_detector = YuNetFaceDetector(model_path)
        detector = _default_detector

    faces = detector.detect(frame)
    result = frame.copy()
    if faces is None:
        return result

    kernel = blur_strength if blur_strength % 2 == 1 else blur_strength + 1
    for face in faces:
        x, y, w, h = (int(v) for v in face[:4])
        x, y = max(x, 0), max(y, 0)
        roi = result[y : y + h, x : x + w]
        if roi.size == 0:
            continue
        result[y : y + h, x : x + w] = cv2.GaussianBlur(roi, (kernel, kernel), 0)
    return result
