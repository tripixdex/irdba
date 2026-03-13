from pathlib import Path

# Single source of truth for repository root.
ROOT_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"

DATABASE_DIR = ROOT_DIR / "database"
DEFAULT_DB_PATH = DATABASE_DIR / "irdba.sqlite"
DEFAULT_SCHEMA_PATH = DATABASE_DIR / "schema.sql"
