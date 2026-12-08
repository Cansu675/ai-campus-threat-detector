"""YOLO tespit modelini data/processed/ altindaki YOLO-formatli veri
setiyle egitir ve en iyi agirligi configs/config.yaml'daki
weights_path konumuna kopyalar.

On kosul: scripts/prepare_ari_dasci_dataset.py (veya esdeger bir
hazirlama scripti) calistirilmis olmali.

Kullanim:
    python scripts/train_model.py
    python scripts/train_model.py --epochs 50 --imgsz 416 --device cpu
    python scripts/train_model.py --fraction 0.02 --epochs 1   # duman testi
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.utils.config import PROJECT_ROOT, load_config

MODEL_CHECKPOINTS = {
    "yolov8s": "yolov8s.pt",
    "yolov8n": "yolov8n.pt",
    "yolov11n": "yolo11n.pt",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="YOLO egitim scripti")
    parser.add_argument(
        "--data",
        default=str(PROJECT_ROOT / "data" / "processed" / "ari_dasci" / "dataset.yaml"),
        help="YOLO dataset.yaml yolu",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Baslangic checkpoint (orn. yolov8n.pt). Varsayilan: config.yaml detection.model",
    )
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=416)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default="cpu")
    parser.add_argument(
        "--fraction",
        type=float,
        default=1.0,
        help="Egitim setinin kullanilacak orani (duman testi icin kucuk deger)",
    )
    parser.add_argument("--name", default="ari_dasci_run")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config()
    det_cfg = config["detection"]

    model_key = args.model or MODEL_CHECKPOINTS.get(det_cfg["model"], f"{det_cfg['model']}.pt")

    from ultralytics import YOLO

    model = YOLO(model_key)
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        fraction=args.fraction,
        name=args.name,
        project=str(PROJECT_ROOT / "models" / "runs"),
    )

    best_weights = results.save_dir / "weights" / "best.pt"
    dest = PROJECT_ROOT / det_cfg["weights_path"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    if best_weights.is_file():
        shutil.copy(best_weights, dest)
        print(f"En iyi agirlik kopyalandi: {dest}")
    else:
        print(f"[uyari] '{best_weights}' bulunamadi; kopyalama atlandi.")

    print(f"Egitim sonuclari: {results.save_dir}")


if __name__ == "__main__":
    main()
