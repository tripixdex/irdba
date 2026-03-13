#!/usr/bin/env python3
from pathlib import Path
import sys
import argparse

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "src"))

from src.runtime.demo_runner import build_database
from src.utils.paths import RAW_DATA_DIR, DEFAULT_DB_PATH, DEFAULT_SCHEMA_PATH


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build SQLite DB from CSV files."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=RAW_DATA_DIR,
        help="Path to CSV folder (default: data/raw)",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Output SQLite path (default: database/irdba.sqlite)",
    )
    parser.add_argument(
        "--schema-path",
        type=Path,
        default=DEFAULT_SCHEMA_PATH,
        help="Output schema path (default: database/schema.sql)",
    )
    args = parser.parse_args()

    build_database(
        data_dir=args.data_dir,
        db_path=args.db_path,
        schema_path=args.schema_path,
    )
    print(f"Database: {args.db_path}")
    print(f"Schema:   {args.schema_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
