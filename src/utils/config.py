"""Proje konfigurasyonunu (configs/config.yaml) okumak icin kucuk yardimci."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "config.yaml"


def load_config(config_path: str | Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """configs/config.yaml dosyasini okuyup dict olarak dondurur.

    Dosya bulunamazsa veya bos ise acik bir hata firlatir; sessizce
    varsayilan degerlere dusmek, yanlis esik/sinif ile calismaya yol
    acabileceginden tercih edilmez.
    """
    path = Path(config_path)
    if not path.is_file():
        raise FileNotFoundError(f"Config dosyasi bulunamadi: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not data:
        raise ValueError(f"Config dosyasi bos veya gecersiz: {path}")

    return data
