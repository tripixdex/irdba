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


def create_database(db_path: Path):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def execute_ddl(conn: sqlite3.Connection, ddl_statements: list[str]):
    for stmt in ddl_statements:
        conn.execute(stmt)
    conn.commit()


def load_csv_into_table(
    conn: sqlite3.Connection,
    table_name: str,
    csv_path: Path,
    batch_size: int = 1000,
):
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        sample_text = f.read(8192)
        delimiter = detect_delimiter(sample_text)
        f.seek(0)

        reader = csv.DictReader(f, delimiter=delimiter)
        columns = [c for c in (reader.fieldnames or []) if c]
        if not columns:
            raise ValueError(f"{csv_path.name}: missing header row")

        placeholders = ",".join("?" for _ in columns)
        cols_sql = ",".join(_q(col) for col in columns)
        sql = f"""
        INSERT INTO {_q(table_name)} ({cols_sql})
        VALUES ({placeholders})
        """

        rows = []
        for row in reader:
            rows.append(normalize_row(row, columns))
            if len(rows) >= batch_size:
                conn.executemany(sql, rows)
                rows.clear()

        if rows:
            conn.executemany(sql, rows)
        conn.commit()


def run_query(conn: sqlite3.Connection, query: str):
    cur = conn.cursor()
    cur.execute(query)
    return cur.fetchall()
