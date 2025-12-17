from pathlib import Path
from typing import List


RAW_DATA_DIR = Path("data/raw")


def list_csv_files() -> List[Path]:
    if not RAW_DATA_DIR.exists():
        return []
    return sorted(RAW_DATA_DIR.glob("*.csv"))
