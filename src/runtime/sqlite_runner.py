import sqlite3
from pathlib import Path
import csv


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
):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=";")
        columns = reader.fieldnames

        placeholders = ",".join("?" for _ in columns)
        sql = f"""
        INSERT INTO {table_name} ({",".join(columns)})
        VALUES ({placeholders})
        """

        rows = [
            tuple(row[col] for col in columns)
            for row in reader
        ]

        conn.executemany(sql, rows)
        conn.commit()


def run_query(conn: sqlite3.Connection, query: str):
    cur = conn.cursor()
    cur.execute(query)
    return cur.fetchall()
