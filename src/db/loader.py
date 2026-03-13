import csv
import sqlite3
from pathlib import Path
import re

from src.utils.csv_utils import detect_delimiter, normalize_row
_SAFE_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _q(ident: str) -> str:
    if _SAFE_IDENT.match(ident or ""):
        return ident
    return '"' + (ident or "").replace('"', '""') + '"'


def load_csv_to_table(conn: sqlite3.Connection, table: str, csv_file: Path):
    with csv_file.open(encoding="utf-8-sig", newline="") as f:
        sample_text = f.read(8192)
        delimiter = detect_delimiter(sample_text)
        f.seek(0)

        reader = csv.DictReader(f, delimiter=delimiter)
        columns = [c for c in (reader.fieldnames or []) if c]
        if not columns:
            raise ValueError(f"{csv_file.name}: missing header row")

        placeholders = ",".join("?" for _ in columns)
        colnames = ",".join(_q(c) for c in columns)

        sql = f'INSERT INTO {_q(table)} ({colnames}) VALUES ({placeholders})'

        rows = []
        for row in reader:
            rows.append(normalize_row(row, columns))

        if rows:
            conn.executemany(sql, rows)
