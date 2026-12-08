"""Acik lisansli silah/bicak tespiti veri setini data/raw/ altina indirir.

Bu script, gercek ogrenci/kisi goruntusu ICERMEYEN, acik lisansli bir
veri seti indirmek icindir (bkz. README.md "Gizlilik ve guvenli
kullanim"). Indirme, kullanicinin KENDI Roboflow hesabi ve API anahtari
ile yapilir; bu repo veya ajan herhangi bir kimlik bilgisi veya veri
seti barindirmaz.

On kosul:
    pip install roboflow
    Roboflow hesabindan alinan API anahtarini ortam degiskeni olarak ayarla:
        # PowerShell:
        $env:ROBOFLOW_API_KEY = "senin-api-anahtarin"

Kullanim:
    python scripts/download_dataset.py --workspace <workspace> --project <project> --version <N>

Ornek (Roboflow Universe'de "weapon detection" aramasiyla bulunan acik
lisansli projelerden biri secilip workspace/project/version degerleri
projenin sayfasindaki "Download Dataset" > "show download code"
kisminda gorulebilir).
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEST_DIR = PROJECT_ROOT / "data" / "raw"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Roboflow veri seti indirici")
    parser.add_argument("--workspace", required=True, help="Roboflow workspace adi")
    parser.add_argument("--project", required=True, help="Roboflow proje adi")
    parser.add_argument("--version", type=int, required=True, help="Veri seti versiyonu")
    parser.add_argument(
        "--format",
        default="yolov8",
        help="Indirme formati (varsayilan: yolov8)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    api_key = os.environ.get("ROBOFLOW_API_KEY")
    if not api_key:
        sys.exit(
            "ROBOFLOW_API_KEY ortam degiskeni ayarli degil.\n"
            "Roboflow hesabindan API anahtarini alip ortam degiskeni olarak "
            "ayarlamadan bu script calismaz (kimlik bilgisi repoya YAZILMAZ)."
        )

    try:
        from roboflow import Roboflow
    except ImportError:
        sys.exit("roboflow paketi kurulu degil. Once: pip install roboflow")

    DEST_DIR.mkdir(parents=True, exist_ok=True)

    rf = Roboflow(api_key=api_key)
    project = rf.workspace(args.workspace).project(args.project)
    dataset = project.version(args.version).download(args.format, location=str(DEST_DIR))

    print(f"Veri seti indirildi: {dataset.location}")
    print(
        "Uyari: indirilen veri setinin lisansini kontrol et; gercek kisi "
        "goruntusu iceren veri setleri bu proje kapsaminda KULLANILMAMALIDIR."
    )


if __name__ == "__main__":
    main()
