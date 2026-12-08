"""Minimal YOLO tespit hatti - proje yol haritasinin 2. adimi.

Bu script, kenar cihazinda calisacak nesne tespit modelinin en kucuk
calisan halidir: bir goruntu/video/webcam kaynagindan kare okur, YOLO
modeliyle tespit yapar ve sonuclari konsola yazdirir + (istege bagli)
isaretli kareyi diske kaydeder.

Henuz YOK: zamansal dogrulama (bkz. src/tracking), uyari iletimi
(bkz. src/alert, src/api), gizlilik katmani (yuz bulanıklastirma).
Bu script sadece "tespit calisiyor mu" sorusuna cevap verir.

Kullanim:
    python -m src.detection.detect --source path/to/image.jpg
    python -m src.detection.detect --source path/to/video.mp4 --save
    python -m src.detection.detect --source 0          # webcam

Not: configs/config.yaml icindeki agirlik yolu (weights_path) henuz
gercek bir egitilmis model icermiyor. Bu dosya yoksa script, hizli
pipeline testi icin Ultralytics'in COCO on-egitimli yolov8n modelini
kullanir; bu model silah/bicak sinifini TANIMAZ, sadece borunun uctan
uca calistigini dogrulamak icindir.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from src.utils.config import load_config, PROJECT_ROOT


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal YOLO tespit hatti")
    parser.add_argument(
        "--source",
        required=True,
        help="Goruntu/video dosya yolu veya webcam indeksi (orn. 0)",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="configs/config.yaml yolu (varsayilan: proje kokundeki config)",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=None,
        help="Guven esigini config dosyasindaki degerin uzerine yazar",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="Isaretli kareleri data/processed/detections altina kaydet",
    )
    return parser.parse_args()


def resolve_weights(weights_path: str) -> str:
    """Config'teki agirlik dosyasi yoksa pipeline testi icin COCO
    on-egitimli yolov8n.pt'ye duser (Ultralytics bunu otomatik indirir)."""
    full_path = PROJECT_ROOT / weights_path
    if full_path.is_file():
        return str(full_path)

    print(
        f"[uyari] '{weights_path}' bulunamadi. Pipeline testi icin "
        "COCO on-egitimli 'yolov8n.pt' kullanilacak (silah/bicak "
        "sinifini TANIMAZ, sadece borunun calistigini dogrular)."
    )
    return "yolov8n.pt"


def main() -> None:
    args = parse_args()
    config = load_config(args.config) if args.config else load_config()

    det_cfg = config["detection"]
    conf_threshold = args.conf if args.conf is not None else det_cfg["conf_threshold"]
    weights = resolve_weights(det_cfg["weights_path"])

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

    save_dir = None
    if args.save:
        save_dir = PROJECT_ROOT / "data" / "processed" / "detections"
        save_dir.mkdir(parents=True, exist_ok=True)

    results = model.predict(
        source=source,
        conf=conf_threshold,
        stream=True,
        verbose=False,
    )

    for i, result in enumerate(results):
        names = result.names
        if len(result.boxes) == 0:
            print(f"[kare {i}] tespit yok")
        for box in result.boxes:
            cls_id = int(box.cls.item())
            cls_name = names.get(cls_id, str(cls_id))
            conf = float(box.conf.item())
            xyxy = [round(v, 1) for v in box.xyxy[0].tolist()]
            print(f"[kare {i}] sinif={cls_name} guven={conf:.2f} kutu={xyxy}")

        if save_dir is not None:
            out_path = save_dir / f"frame_{i:05d}.jpg"
            result.save(filename=str(out_path))


if __name__ == "__main__":
    main()
