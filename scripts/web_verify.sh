#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(python - <<'PY'
from src.utils.paths import ROOT_DIR
print(ROOT_DIR)
PY
)"
export PYTHONPATH="${ROOT_DIR}:${ROOT_DIR}/src"

echo "IRDBA Web DB verification"
echo "Working directory: ${ROOT_DIR}"

python - <<'PY'
import sqlite3
from pathlib import Path

from src.runtime.demo_runner import build_database
from src.utils.paths import RAW_DATA_DIR, DEFAULT_DB_PATH, DEFAULT_SCHEMA_PATH

build_database(
    data_dir=RAW_DATA_DIR,
    db_path=DEFAULT_DB_PATH,
    schema_path=DEFAULT_SCHEMA_PATH,
)

conn = sqlite3.connect(DEFAULT_DB_PATH)
conn.execute("PRAGMA foreign_keys = ON;")

csv_counts = {}
for csv_path in sorted(RAW_DATA_DIR.glob("*.csv")):
    with csv_path.open(encoding="utf-8-sig") as f:
        rows = sum(1 for _ in f) - 1
    csv_counts[csv_path.stem] = max(rows, 0)

db_counts = {}
for table in csv_counts.keys():
    cur = conn.execute(f'SELECT COUNT(*) FROM "{table}";')
    db_counts[table] = int(cur.fetchone()[0])

fk_issues = conn.execute("PRAGMA foreign_key_check;").fetchall()
conn.close()

print("CSV row counts:", csv_counts)
print("DB row counts:", db_counts)
if csv_counts != db_counts:
    raise SystemExit("Row count mismatch between CSV and DB.")

print("Foreign key check:", "OK" if not fk_issues else fk_issues)
if fk_issues:
    raise SystemExit("Foreign key violations detected.")

print("Verification OK.")
PY
