from pathlib import Path
from rich.console import Console
from rich.syntax import Syntax

console = Console()

SCHEMA_PATH = Path("database/schema.sql")


def show_schema():
    if not SCHEMA_PATH.exists():
        console.print("[red]Schema file not found. Build database first.[/red]")
        return

    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    syntax = Syntax(sql, "sql", theme="monokai", line_numbers=True)
    console.print(syntax)
