import sqlite3
from pathlib import Path
from rich.console import Console
from rich.table import Table

from src.utils.paths import DEFAULT_DB_PATH

console = Console()


def _get_tables(conn):
    cur = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    )
    return [r[0] for r in cur.fetchall()]


def _get_columns(conn, table):
    cur = conn.execute(f'PRAGMA table_info("{table}");')
    return [(r[1], r[2], r[5]) for r in cur.fetchall()]  # name, type, pk


def _null_stats(conn, table, column):
    cur = conn.execute(
        f'SELECT COUNT(*) FROM "{table}" WHERE "{column}" IS NULL OR "{column}" = "";'
    )
    return cur.fetchone()[0]


def _duplicate_pk(conn, table, pk):
    cur = conn.execute(
        f'''
        SELECT COUNT(*) FROM (
            SELECT "{pk}" FROM "{table}"
            GROUP BY "{pk}"
            HAVING COUNT(*) > 1
        );
        '''
    )
    return cur.fetchone()[0]


def _numeric_outliers(conn, table, column):
    cur = conn.execute(
        f'SELECT "{column}" FROM "{table}" WHERE "{column}" IS NOT NULL;'
    )
    values = [r[0] for r in cur.fetchall() if isinstance(r[0], (int, float))]
    if len(values) < 4:
        return 0

    values.sort()
    q1 = values[len(values) // 4]
    q3 = values[(len(values) * 3) // 4]
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr

    return sum(1 for v in values if v < low or v > high)


def show_data_quality(db_path: Path = DEFAULT_DB_PATH):
    if not db_path.exists():
        console.print("[red]Database not found.[/red]")
        return

    with sqlite3.connect(db_path) as conn:
        tables = _get_tables(conn)

        console.rule("[bold cyan]Data Quality Report[/bold cyan]")

        for table in tables:
            table_view = Table(title=f"Table: {table}", show_header=True)
            table_view.add_column("Column")
            table_view.add_column("Nulls")
            table_view.add_column("PK Duplicates")
            table_view.add_column("Outliers")

            columns = _get_columns(conn, table)

            pk_column = next((c[0] for c in columns if c[2] == 1), None)

            for col, col_type, _ in columns:
                nulls = _null_stats(conn, table, col)
                pk_dups = _duplicate_pk(conn, table, col) if col == pk_column else "-"
                outliers = (
                    _numeric_outliers(conn, table, col)
                    if col_type.upper() in ("INTEGER", "REAL")
                    else "-"
                )

                table_view.add_row(
                    col,
                    str(nulls),
                    str(pk_dups),
                    str(outliers),
                )

            console.print(table_view)
