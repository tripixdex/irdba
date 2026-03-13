import sqlite3
from pathlib import Path
from rich.console import Console
from rich.table import Table

from src.utils.paths import DEFAULT_DB_PATH

console = Console()


def _read_multiline_sql():
    console.print("[bold cyan]Enter SQL query (end with ';')[/bold cyan]")
    lines = []
    while True:
        line = input("SQL> ").strip()
        if not line:
            continue
        lines.append(line)
        if line.endswith(";"):
            break
    return "\n".join(lines)


def run_sql_query(db_path: Path = DEFAULT_DB_PATH):
    if not db_path.exists():
        console.print("[red]Database not found. Build database first.[/red]")
        return

    query = _read_multiline_sql()

    try:
        with sqlite3.connect(db_path) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.execute(query)

            if cur.description:
                columns = [c[0] for c in cur.description]
                rows = cur.fetchall()

                table = Table(show_header=True, header_style="bold magenta")
                for col in columns:
                    table.add_column(col)

                for row in rows:
                    table.add_row(*[str(v) for v in row])

                console.print(table)
            else:
                console.print(
                    f"[green]Query executed successfully. Rows affected: {cur.rowcount}[/green]"
                )

    except Exception as e:
        console.print(f"[red]SQL error:[/red] {e}")
