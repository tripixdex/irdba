from pathlib import Path
from typing import List

from src.utils.paths import RAW_DATA_DIR


def list_csv_files() -> List[Path]:
    if not RAW_DATA_DIR.exists():
        return []
    return sorted(RAW_DATA_DIR.glob("*.csv"))
