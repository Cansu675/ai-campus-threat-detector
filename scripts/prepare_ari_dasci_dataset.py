"""data/raw/ari_dasci/ altindaki Pascal VOC (XML) etiketli pistol/knife
veri setini YOLO formatina cevirir ve train/val olarak boler.

Girdi (download_ari_dasci_dataset.py tarafindan olusturulur):
    data/raw/ari_dasci/Pistol detection/Weapons/*.jpg
    data/raw/ari_dasci/Pistol detection/xmls/*.xml      (sinif: pistol)
    data/raw/ari_dasci/Knife_detection/Images/*.jpg|JPG
    data/raw/ari_dasci/Knife_detection/annotations/*.xml (sinif: knife)

Cikti:
    data/processed/ari_dasci/images/{train,val}/*.jpg
    data/processed/ari_dasci/labels/{train,val}/*.txt   (YOLO formati)
    data/processed/ari_dasci/dataset.yaml

Sinif eslemesi (configs/config.yaml ile hizali): pistol -> firearm,
knife -> knife.

Kullanim:
    python scripts/prepare_ari_dasci_dataset.py --val-ratio 0.15
"""
from __future__ import annotations

import argparse
import random
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "ari_dasci"
OUT_DIR = PROJECT_ROOT / "data" / "processed" / "ari_dasci"

CLASS_MAP = {"pistol": "firearm", "knife": "knife"}
CLASSES = ["firearm", "knife"]

SOURCES = [
    (RAW_DIR / "Pistol detection" / "Weapons", RAW_DIR / "Pistol detection" / "xmls"),
    (RAW_DIR / "Knife_detection" / "Images", RAW_DIR / "Knife_detection" / "annotations"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="VOC XML -> YOLO donusturucu")
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def find_image(images_dir: Path, stem: str) -> Path | None:
    for ext in (".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"):
        candidate = images_dir / f"{stem}{ext}"
        if candidate.is_file():
            return candidate
    return None


def convert_annotation(xml_path: Path) -> tuple[list[str], bool]:
    """XML'i YOLO satirlarina cevirir. Taninmayan sinif varsa atlanir."""
    root = ET.parse(xml_path).getroot()
    size = root.find("size")
    img_w = float(size.findtext("width"))
    img_h = float(size.findtext("height"))

    lines = []
    skipped_unknown = False
    for obj in root.findall("object"):
        raw_name = obj.findtext("name", "").strip().lower()
        class_name = CLASS_MAP.get(raw_name)
        if class_name is None:
            skipped_unknown = True
            continue
        class_id = CLASSES.index(class_name)

        box = obj.find("bndbox")
        xmin = float(box.findtext("xmin"))
        ymin = float(box.findtext("ymin"))
        xmax = float(box.findtext("xmax"))
        ymax = float(box.findtext("ymax"))

        x_center = ((xmin + xmax) / 2) / img_w
        y_center = ((ymin + ymax) / 2) / img_h
        width = (xmax - xmin) / img_w
        height = (ymax - ymin) / img_h

        lines.append(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}")

    return lines, skipped_unknown


def main() -> None:
    args = parse_args()
    random.seed(args.seed)

    if not RAW_DIR.is_dir():
        raise SystemExit(
            f"'{RAW_DIR}' bulunamadi. Once: python scripts/download_ari_dasci_dataset.py"
        )

    pairs: list[tuple[Path, Path]] = []  # (image_path, xml_path)
    skipped_no_image = 0
    skipped_unknown_class = 0

    for images_dir, labels_dir in SOURCES:
        for xml_path in sorted(labels_dir.glob("*.xml")):
            image_path = find_image(images_dir, xml_path.stem)
            if image_path is None:
                skipped_no_image += 1
                continue
            pairs.append((image_path, xml_path))

    if not pairs:
        raise SystemExit("Hic eslesen goruntu/etiket bulunamadi.")

    random.shuffle(pairs)
    val_count = int(len(pairs) * args.val_ratio)
    splits = {"val": pairs[:val_count], "train": pairs[val_count:]}

    for split, split_pairs in splits.items():
        img_out = OUT_DIR / "images" / split
        lbl_out = OUT_DIR / "labels" / split
        img_out.mkdir(parents=True, exist_ok=True)
        lbl_out.mkdir(parents=True, exist_ok=True)

        for image_path, xml_path in split_pairs:
            lines, had_unknown = convert_annotation(xml_path)
            if had_unknown:
                skipped_unknown_class += 1
            if not lines:
                continue

            dest_image = img_out / image_path.name
            shutil.copy(image_path, dest_image)
            (lbl_out / f"{image_path.stem}.txt").write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )

    dataset_yaml = OUT_DIR / "dataset.yaml"
    dataset_yaml.write_text(
        "path: " + str(OUT_DIR).replace("\\", "/") + "\n"
        "train: images/train\n"
        "val: images/val\n"
        "names:\n"
        + "\n".join(f"  {i}: {name}" for i, name in enumerate(CLASSES))
        + "\n",
        encoding="utf-8",
    )

    print(f"Train: {len(splits['train'])} goruntu, Val: {len(splits['val'])} goruntu")
    print(f"Goruntusu bulunamayan etiket sayisi: {skipped_no_image}")
    print(f"Taninmayan sinif iceren dosya sayisi: {skipped_unknown_class}")
    print(f"Cikti: {OUT_DIR}")
    print(f"Dataset yaml: {dataset_yaml}")


if __name__ == "__main__":
    main()
