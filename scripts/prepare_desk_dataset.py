"""hhh134/YOLO-DeskDataset goruntulerini, mevcut ari_dasci egitim
setine HARD-NEGATIVE (arka plan) ornek olarak ekler.

Bu veri setindeki 80 sinif (kalem, cetvel, makas, vb.) bizim icin
onemli degil - amac yeni bir sinif eklemek degil, modelin "elde
tutulan uzun/ince nesne = her zaman silah degildir" ogrenmesini
saglamak (bkz. proje sohbet gecmisi: kalem -> firearm yanlis
pozitifi). Bu nedenle her goruntu icin ORIJINAL etiketler atilir ve
BOS bir .txt dosyasi yazilir (YOLO formatinda bos dosya = "bu
goruntude firearm/knife yok").

Augmente edilmis kopyalar (dosya adinda "_aug" geçenler) atlanir;
aksi halde ayni sahnenin onlarca neredeyse ozdes kopyasi egitim
setini gereksiz sisirir ve CPU egitim suresini uzatir.

Kullanim:
    python scripts/prepare_desk_dataset.py
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.utils.config import PROJECT_ROOT

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "desk_dataset" / "dataset"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "ari_dasci"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def is_augmented(path: Path) -> bool:
    return "_aug" in path.stem.lower()


def collect_source_images() -> list[Path]:
    images: list[Path] = []
    for subdir in ("train/images", "val/images"):
        folder = RAW_DIR / subdir
        if not folder.is_dir():
            continue
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() in IMAGE_EXTENSIONS and not is_augmented(path):
                images.append(path)
    return images


def add_as_background(
    images: list[Path], split: str, dest_images: Path, dest_labels: Path
) -> int:
    dest_images.mkdir(parents=True, exist_ok=True)
    dest_labels.mkdir(parents=True, exist_ok=True)
    count = 0
    for src in images:
        dest_name = f"desk_{src.name}"
        shutil.copy2(src, dest_images / dest_name)
        (dest_labels / f"desk_{src.stem}.txt").write_text("", encoding="utf-8")
        count += 1
    return count


def main() -> None:
    images = collect_source_images()
    if not images:
        raise SystemExit(
            f"Hic goruntu bulunamadi: {RAW_DIR}. Once scripts/download_desk_dataset.py "
            "calistirildi mi kontrol edin."
        )

    # %85 train / %15 val - mevcut ari_dasci bolunmesiyle tutarli (seed yerine
    # sirali kesim yeterli: kaynak veri setinde zaten anlamli bir sira yok).
    split_point = round(len(images) * 0.85)
    train_images = images[:split_point]
    val_images = images[split_point:]

    n_train = add_as_background(
        train_images,
        "train",
        PROCESSED_DIR / "images" / "train",
        PROCESSED_DIR / "labels" / "train",
    )
    n_val = add_as_background(
        val_images,
        "val",
        PROCESSED_DIR / "images" / "val",
        PROCESSED_DIR / "labels" / "val",
    )

    print(
        f"[bilgi] {n_train} train + {n_val} val hard-negative goruntu eklendi "
        f"(toplam {n_train + n_val}, augmente kopyalar atlandi)."
    )
    print(f"[bilgi] hedef: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
