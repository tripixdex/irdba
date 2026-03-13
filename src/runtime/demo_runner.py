from __future__ import annotations
from src.schema.fk_calibration import calibrate_foreign_keys
from src.schema.fk_graph import topological_sort_tables

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence

from src.runtime import app_service
from src.runtime.sqlite_runner import create_database, execute_ddl, load_csv_into_table
from src.schema.ddl_generator import generate_schema_ddl
from src.utils.paths import ROOT_DIR


DEFAULT_DATA_DIR = ROOT_DIR / "data" / "raw"
DEFAULT_DB_PATH = ROOT_DIR / "database" / "demo.sqlite"
DEFAULT_SCHEMA_PATH = ROOT_DIR / "database" / "demo_schema.sql"


@dataclass(frozen=True)
class ForeignKeyInfo:
    from_column: str
    to_table: str
    to_column: str


@dataclass(frozen=True)
class ColumnInfo:
    name: str
    col_type: str
    is_pk: bool


@dataclass(frozen=True)
class TableOverview:
    name: str
    row_count: int
    columns: List[ColumnInfo]
    foreign_keys: List[ForeignKeyInfo]


def build_database(
    data_dir: Path = DEFAULT_DATA_DIR,
    db_path: Path = DEFAULT_DB_PATH,
    schema_path: Path = DEFAULT_SCHEMA_PATH,
) -> None:
    """
    Build SQLite database from CSV files in data_dir.
    """
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    schemas, fks = app_service.analyze(data_dir=data_dir)

    ddl = generate_schema_ddl(schemas, fks)

    schema_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.write_text("\n".join(ddl) + "\n", encoding="utf-8")

    conn = create_database(db_path)
    try:
        execute_ddl(conn, ddl)

        load_order = topological_sort_tables(list(schemas.keys()), fks)
        for table in load_order:
            csv_path = data_dir / f"{table}.csv"
            load_csv_into_table(conn, table, csv_path)
    finally:
        conn.close()


def _fetch_tables(conn: sqlite3.Connection) -> List[str]:
    cur = conn.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type='table' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name;"
    )
    return [row[0] for row in cur.fetchall()]


def _fetch_columns(conn: sqlite3.Connection, table: str) -> List[ColumnInfo]:
    cur = conn.execute(f'PRAGMA table_info("{table}");')
    columns: List[ColumnInfo] = []
    for _, name, col_type, _, _, pk in cur.fetchall():
        columns.append(
            ColumnInfo(
                name=name,
                col_type=col_type,
                is_pk=bool(pk),
            )
        )
    return columns


def _fetch_foreign_keys(conn: sqlite3.Connection, table: str) -> List[ForeignKeyInfo]:
    cur = conn.execute(f'PRAGMA foreign_key_list("{table}");')
    fks: List[ForeignKeyInfo] = []
    for _, _, to_table, from_col, to_col, *_ in cur.fetchall():
        fks.append(
            ForeignKeyInfo(
                from_column=from_col,
                to_table=to_table,
                to_column=to_col,
            )
        )
    return fks


def collect_schema_overview(db_path: Path = DEFAULT_DB_PATH) -> List[TableOverview]:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        tables = _fetch_tables(conn)
        overview: List[TableOverview] = []

        for table in tables:
            cur = conn.execute(f'SELECT COUNT(*) FROM "{table}";')
            row_count = int(cur.fetchone()[0])
            columns = _fetch_columns(conn, table)
            fks = _fetch_foreign_keys(conn, table)
            overview.append(
                TableOverview(
                    name=table,
                    row_count=row_count,
                    columns=columns,
                    foreign_keys=fks,
                )
            )
    finally:
        conn.close()

    return overview


def _format_table_overview(table: TableOverview) -> str:
    lines = [f"Table: {table.name} (rows: {table.row_count})"]
    for col in table.columns:
        pk_flag = " [PK]" if col.is_pk else ""
        lines.append(f"  - {col.name}: {col.col_type}{pk_flag}")

    if table.foreign_keys:
        lines.append("  Foreign keys:")
        for fk in table.foreign_keys:
            lines.append(
                f"    • {fk.from_column} → {fk.to_table}.{fk.to_column}"
            )
    else:
        lines.append("  Foreign keys: not enforced (inference pending)")

    return "\n".join(lines)


def render_schema_overview(overview: Sequence[TableOverview]) -> str:
    return "\n\n".join(_format_table_overview(t) for t in overview)


def _render_rows(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    rows = list(rows)
    widths = [len(h) for h in headers]

    for row in rows:
        for idx, value in enumerate(row):
            widths[idx] = max(widths[idx], len(str(value)))

    header_line = " | ".join(f"{h:<{widths[i]}}" for i, h in enumerate(headers))
    separator = "-+-".join("-" * w for w in widths)

    body_lines = [
        " | ".join(f"{str(value):<{widths[i]}}" for i, value in enumerate(row))
        for row in rows
    ]

    return "\n".join([header_line, separator, *body_lines]) if body_lines else header_line


def run_sample_queries(db_path: Path = DEFAULT_DB_PATH) -> List[str]:
    queries = [
        (
            "Top 5 customers by revenue",
            """
            SELECT c.customer_id,
                   c."имя" AS customer_name,
                   COUNT(o.order_id) AS orders,
                   SUM(o.total_price) AS total_amount
            FROM customer c
            JOIN orders o ON o.customer_id = c.customer_id
            GROUP BY c.customer_id, c."имя"
            ORDER BY total_amount DESC
            LIMIT 5;
            """,
        ),
        (
            "Delivery status distribution",
            """
            SELECT d."статус" AS status,
                   COUNT(*) AS deliveries
            FROM deliveries d
            GROUP BY d."статус"
            ORDER BY deliveries DESC;
            """,
        ),
        (
            "Recent daily revenue & deliveries",
            """
            SELECT o.order_date AS date,
                   COUNT(o.order_id) AS orders,
                   SUM(o.total_price) AS revenue,
                   SUM(CASE WHEN d."статус" = 'Доставлено' THEN 1 ELSE 0 END) AS delivered
            FROM orders o
            LEFT JOIN deliveries d ON d."заказ_id" = o.order_id
            GROUP BY o.order_date
            ORDER BY o.order_date DESC
            LIMIT 5;
            """,
        ),
    ]

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    results: List[str] = []
    try:
        for title, sql in queries:
            cur = conn.execute(sql)
            headers = [col[0] for col in cur.description] if cur.description else []
            rows = cur.fetchall()
            formatted = _render_rows(headers, rows)
            results.append(f"{title}\n{formatted}")
    finally:
        conn.close()

    return results


def run_demo(
    data_dir: Path = DEFAULT_DATA_DIR,
    db_path: Path = DEFAULT_DB_PATH,
    schema_path: Path = DEFAULT_SCHEMA_PATH,
) -> None:
    print("[1/3] Building SQLite database from CSVs...")
    build_database(data_dir=data_dir, db_path=db_path, schema_path=schema_path)
    print(f"       ✓ Database ready at {db_path}")
    print(f"       ✓ Demo schema written to {schema_path}")

    print("\n[2/3] Schema overview")
    overview = collect_schema_overview(db_path)
    print(render_schema_overview(overview))

    print("\n[3/3] Sample SQL queries")
    for block in run_sample_queries(db_path):
        print("\n" + block)


if __name__ == "__main__":
    run_demo()
