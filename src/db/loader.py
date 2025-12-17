import csv
import sqlite3
from pathlib import Path


def load_csv_to_table(conn: sqlite3.Connection, table: str, csv_file: Path):
    with csv_file.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        columns = reader.fieldnames

        placeholders = ",".join(["?"] * len(columns))
        colnames = ",".join([f'"{c}"' for c in columns])

        sql = f'INSERT INTO "{table}" ({colnames}) VALUES ({placeholders})'

        rows = []
        for row in reader:
            rows.append([row[c] if row[c] != "" else None for c in columns])

        conn.executemany(sql, rows)
