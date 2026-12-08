"""Tespit + ByteTrack takip + ardisik kare dogrulama - proje yol
haritasinin 3. adimi.

Onceki adim (src/detection/detect.py) sadece tek karedeki tespitleri
yazdiriyordu. Bu script, Ultralytics'in gomulu ByteTrack entegrasyonu
(model.track) ile nesneleri kareler arasinda takip eder ve bir
tespitin configs/config.yaml'daki pencerede (varsayilan ~100-150 ms,
kamera FPS'ine bagli 3-5 ardisik kare) tutarli sekilde gorulmesini
bekler; sadece boyle DOGRULANAN tespitleri "olay" olarak yazdirir.

Henuz YOK: uyari iletimi (src/alert, src/api), gizlilik katmani (yuz
bulanıklastirma).

Kullanim:
    python -m src.tracking.track --source path/to/video.mp4
    python -m src.tracking.track --source 0 --fps 30   # webcam, FPS bilinmiyorsa elle verin
"""
from __future__ import annotations

import argparse

import cv2

from src.detection.detect import resolve_weights
from src.tracking.verifier import TemporalVerifier, TrackedDetection
from src.utils.config import load_config


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Tespit + takip + ardisik kare dogrulama")
    parser.add_argument("--source", required=True, help="Video dosya yolu veya webcam indeksi (orn. 0)")
    parser.add_argument("--config", default=None)
    parser.add_argument("--conf", type=float, default=None, help="Guven esigini config'in uzerine yazar")
    parser.add_argument(
        "--fps",
        type=float,
        default=None,
        help="Kaynagin FPS'i otomatik okunamiyorsa (orn. webcam) elle belirtin",
    )
    parser.add_argument(
        "--imgsz",
        type=int,
        default=384,
        help="Cikarim goruntu boyutu (varsayilan egitimle ayni: 384). "
        "CPU'da daha hizli calismak icin kucultulebilir (orn. 320).",
    )
    return parser.parse_args()


def resolve_fps(source: str, override: float | None) -> float:
    if override is not None:
        return override
    if isinstance(source, str) and not source.isdigit():
        cap = cv2.VideoCapture(source)
        fps = cap.get(cv2.CAP_PROP_FPS)
        cap.release()
        if fps and fps > 1:
            return fps
    return 30.0  # webcam veya okunamayan FPS icin varsayilan


def main() -> None:
    args = parse_args()
    config = load_config(args.config) if args.config else load_config()
    det_cfg = config["detection"]
    track_cfg = config["tracking"]

    conf_threshold = args.conf if args.conf is not None else det_cfg["conf_threshold"]
    weights = resolve_weights(det_cfg["weights_path"])

    fps = resolve_fps(args.source, args.fps)
    verifier = TemporalVerifier(
        min_consecutive_frames=track_cfg["min_consecutive_frames"],
        max_consecutive_frames=track_cfg["max_consecutive_frames"],
        window_ms=track_cfg["window_ms"],
        fps=fps,
    )
    print(f"[bilgi] fps={fps:.1f}, dogrulama penceresi={verifier.required_frames} ardisik kare")

    try:
        from ultralytics import YOLO
    except ImportError as exc:  # pragma: no cover - ortam kurulum hatasi
        raise SystemExit(
            "ultralytics paketi bulunamadi. Once: pip install -r requirements.txt"
        ) from exc

    model = YOLO(weights)

    source: str | int = args.source
    if isinstance(source, str) and source.isdigit():
        source = int(source)

    results = model.track(
        source=source,
        conf=conf_threshold,
        imgsz=args.imgsz,
        tracker="bytetrack.yaml",
        persist=True,
        stream=True,
        verbose=False,
    )

    for result in results:
        names = result.names
        tracks: list[TrackedDetection] = []
        if result.boxes.id is not None:
            for box in result.boxes:
                cls_id = int(box.cls.item())
                tracks.append(
                    TrackedDetection(
                        track_id=int(box.id.item()),
                        class_id=cls_id,
                        class_name=names.get(cls_id, str(cls_id)),
                    )
                )

        for event in verifier.update(tracks):
            print(
                f"[OLAY DOGRULANDI] track_id={event.track_id} sinif={event.class_name} "
                f"kare={event.frame_index} ardisik_kare={event.consecutive_frames}"
            )


if __name__ == "__main__":
    main()
