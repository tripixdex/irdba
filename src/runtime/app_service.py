from pathlib import Path
import sqlite3

from src.profiling.csv_profiler import profile_csv
from src.profiling.stats import detect_primary_key_candidates
from src.schema.designer import design_table_schema
from src.schema.matcher import detect_foreign_keys
from src.schema.fk_calibration import calibrate_foreign_keys
from src.schema.ddl_generator import generate_schema_ddl
from src.runtime.sqlite_runner import execute_ddl, load_csv_into_table
from src.utils.paths import DEFAULT_DB_PATH, RAW_DATA_DIR


DATA_DIR = RAW_DATA_DIR
DB_PATH = DEFAULT_DB_PATH


def analyze(data_dir: Path = DATA_DIR):
    profiles = {}
    schemas = {}

    for csv in sorted(data_dir.glob("*.csv")):
        profile = profile_csv(csv)
        table = csv.stem

        profiles[table] = profile
        pk = detect_primary_key_candidates(profile)

        schemas[table] = design_table_schema(
            table_name=table,
            profile=profile,
            pk_candidates=pk,
        )

    fks_raw = detect_foreign_keys(schemas, profiles)
    fks = calibrate_foreign_keys(fks_raw, schemas)

    return schemas, fks


def create_database(schemas, fks, data_dir: Path = DATA_DIR, db_path: Path = DB_PATH):
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")

    ddl = generate_schema_ddl(schemas, fks)
    execute_ddl(conn, ddl)

    for table in schemas:
        load_csv_into_table(conn, table, data_dir / f"{table}.csv")

    conn.close()


def demo_query():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("""
        SELECT c.имя, SUM(o.total_price)
        FROM customer c
        JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id
    """)
    rows = cur.fetchall()
    conn.close()
    return rows
