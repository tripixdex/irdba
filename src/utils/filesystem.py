from pathlib import Path
from typing import List

from src.utils.paths import ROOT_DIR

RAW_DATA_DIR = ROOT_DIR / "data" / "raw"


def list_csv_files() -> List[Path]:
    if not RAW_DATA_DIR.exists():
        return []
    return sorted(RAW_DATA_DIR.glob("*.csv"))
