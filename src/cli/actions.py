from pathlib import Path
from rich.console import Console
from rich.prompt import Confirm
from rich.syntax import Syntax

from src.runtime.demo_runner import collect_schema_overview, render_schema_overview
from src.utils.paths import DEFAULT_DB_PATH, DEFAULT_SCHEMA_PATH

console = Console()

def show_schema(
    db_path: Path = DEFAULT_DB_PATH,
    schema_path: Path = DEFAULT_SCHEMA_PATH,
):
    if db_path.exists():
        overview = collect_schema_overview(db_path)
        console.rule("[bold cyan]Schema Overview[/bold cyan]")
        console.print(render_schema_overview(overview))
    else:
        console.print("[yellow]Database not found. Build database first.[/yellow]")

    if not schema_path.exists():
        return

    if Confirm.ask("Show raw DDL from schema.sql?", default=False):
        sql = schema_path.read_text(encoding="utf-8")
        syntax = Syntax(sql, "sql", theme="monokai", line_numbers=True)
        console.print(syntax)
