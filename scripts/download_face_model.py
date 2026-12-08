"""Yuz bulaniklastirma (src/alert/face_blur.py) icin kullanilan YuNet
yuz tespit modelini (ONNX, ~230 KB) models/weights/ altina indirir.

Bu surumdeki opencv-python paketi klasik Haar cascade siniflarini
icermedigi icin (bkz. face_blur.py docstring), DNN tabanli YuNet
modeli kullanilir.

Kaynak: OpenCV Zoo (Apache 2.0)
https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet

Kullanim:
    python scripts/download_face_model.py
"""
from __future__ import annotations

import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEST = PROJECT_ROOT / "models" / "weights" / "face_detection_yunet.onnx"
URL = (
    "https://github.com/opencv/opencv_zoo/raw/main/models/"
    "face_detection_yunet/face_detection_yunet_2023mar.onnx"
)


def main() -> None:
    if DEST.is_file():
        print(f"'{DEST}' zaten mevcut, indirme atlandi.")
        return

    DEST.parent.mkdir(parents=True, exist_ok=True)
    print(f"Indiriliyor: {URL}")
    urllib.request.urlretrieve(URL, DEST)
    print(f"Indirildi: {DEST}")


if __name__ == "__main__":
    main()
