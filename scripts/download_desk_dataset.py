"""hhh134/YOLO-DeskDataset (HuggingFace, CC BY 4.0) indirir.

Bu veri seti kalem/cetvel/makas gibi 80 masa-ustu nesne sinifi icerir
(hicbiri silah degil). Amacimiz bunlari YENI bir sinif olarak eklemek
degil - scripts/prepare_desk_dataset.py'nin bu goruntuleri ETIKETSIZ
(hard-negative/arka plan) olarak modelin egitim setine katmasi icin
sadece ham dosyalari indirmek (bkz. proje sohbet gecmisi: "kalem"
yanlis pozitifini azaltma denemesi).

Kullanim:
    python scripts/download_desk_dataset.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from huggingface_hub import snapshot_download

from src.utils.config import PROJECT_ROOT

TARGET_DIR = PROJECT_ROOT / "data" / "raw" / "desk_dataset"


def main() -> None:
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[bilgi] hhh134/YOLO-DeskDataset indiriliyor -> {TARGET_DIR}")
    snapshot_download(
        repo_id="hhh134/YOLO-DeskDataset",
        repo_type="dataset",
        local_dir=str(TARGET_DIR),
    )
    print("[bilgi] indirme tamamlandi.")


if __name__ == "__main__":
    main()
