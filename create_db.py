from pathlib import Path
import sqlite3
import os

from src.profiling.csv_profiler import profile_csv
from src.profiling.stats import detect_primary_key_candidates
from src.schema.designer import design_table_schema
from src.schema.ddl_generator import generate_schema_ddl
from src.schema.matcher import detect_foreign_keys
from src.schema.fk_calibration import calibrate_foreign_keys
from src.runtime.sqlite_runner import execute_ddl, load_csv_into_table

DATA_DIR = Path("tests/fixtures")
DB_PATH = Path("database/irdba.sqlite")


def main():
    if DB_PATH.exists():
        print("[INFO] Removing existing database/irdba.sqlite")
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    # --- EXPLICIT DATASET DEFINITION ---
    datasets = {
        "customer": DATA_DIR / "simple_customer.csv",
        "orders": DATA_DIR / "simple_orders.csv",
    }

    # --- PROFILE CSV ---
    profiles = {
        table: profile_csv(path)
        for table, path in datasets.items()
    }

    # --- DESIGN SCHEMA ---
    schemas = {
        table: design_table_schema(
            table,
            profile,
            detect_primary_key_candidates(profile),
        )
        for table, profile in profiles.items()
    }

    # --- DETECT & CALIBRATE FKS ---
    fks_raw = detect_foreign_keys(schemas, profiles)
    fks = calibrate_foreign_keys(fks_raw, schemas)

    # --- GENERATE & EXECUTE DDL ---
    ddl = generate_schema_ddl(schemas, fks)
    execute_ddl(conn, ddl)

    # --- LOAD DATA ---
    for table, csv_path in datasets.items():
        load_csv_into_table(conn, table, csv_path)

    # --- DEMO QUERY ---
    print("\n=== DEMO QUERY RESULT ===")
    cursor = conn.execute("SELECT customer_id, имя FROM customer")
    for row in cursor.fetchall():
        print(row)

    conn.close()


if __name__ == "__main__":
    main()
