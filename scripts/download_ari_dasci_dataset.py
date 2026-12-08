"""ari-dasci/OD-WeaponDetection (Pistol detection + Knife_detection) veri
setini data/raw/ari_dasci/ altina indirir.

Kaynak: https://github.com/ari-dasci/OD-WeaponDetection (CC BY 4.0)

Bu veri seti acik, halihazirda yayinlanmis internet/gozetim kamerasi
goruntulerinden olusur (gercek, tanimlanabilir kisiler icerebilir).
Projenin gizlilik ilkesi ("gercek kisi/ogrenci goruntusu kullanilmaz")
BU PROJENIN KENDI CEKECEGI goruntuler (okul kamerasi, ogrenciler) icin
gecerlidir; ucuncu taraf acik lisansli veri setlerindeki kisiler bu
kapsamin disindadir (bkz. docs/dataset.md).

Repo, Pistol detection ve Knife_detection disinda da klasorler
icerdiginden (Pistol/Knife classification, vb.), tum repoyu indirmek
yerine git'in partial clone + sparse-checkout ozellikleri ile sadece
ihtiyac duyulan iki klasor cekilir (~900 MB).

On kosul: git (>= 2.25, sparse-checkout destegi).

Kullanim:
    python scripts/download_ari_dasci_dataset.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/ari-dasci/OD-WeaponDetection.git"
SPARSE_PATHS = ["Pistol detection", "Knife_detection"]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEST_DIR = PROJECT_ROOT / "data" / "raw" / "ari_dasci"


def run(cmd: list[str], cwd: Path) -> None:
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> None:
    if DEST_DIR.exists() and any(DEST_DIR.iterdir()):
        sys.exit(
            f"'{DEST_DIR}' zaten dolu. Yeniden indirmek icin once bu "
            "klasoru temizleyin."
        )

    with tempfile.TemporaryDirectory() as tmp:
        clone_dir = Path(tmp) / "OD-WeaponDetection"
        print("Repo klonlaniyor (partial clone)...")
        run(
            [
                "git", "clone", "--depth", "1", "--filter=blob:none",
                "--no-checkout", REPO_URL, str(clone_dir),
            ],
            cwd=Path(tmp),
        )

        print("Sparse-checkout ile sadece Pistol detection + Knife_detection seciliyor...")
        run(["git", "sparse-checkout", "init", "--cone"], cwd=clone_dir)
        run(["git", "sparse-checkout", "set", *SPARSE_PATHS], cwd=clone_dir)
        run(["git", "checkout", "master"], cwd=clone_dir)

        DEST_DIR.mkdir(parents=True, exist_ok=True)
        for sub in SPARSE_PATHS:
            shutil.move(str(clone_dir / sub), str(DEST_DIR / sub))
        license_file = clone_dir / "License.md"
        if license_file.is_file():
            shutil.copy(license_file, DEST_DIR / "License.md")

    print(f"Indirildi: {DEST_DIR}")
    print(
        "Not: Bu veri seti CC BY 4.0 lisanslidir; kullanirken projeye "
        "atif yapin (bkz. data/raw/ari_dasci/License.md)."
    )
    print("Sonraki adim: python scripts/prepare_ari_dasci_dataset.py")


if __name__ == "__main__":
    main()
