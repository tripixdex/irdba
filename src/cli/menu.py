from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sqlite3
from typing import Any, Dict, List, Optional

from rich.console import Console
from rich.prompt import Confirm, Prompt
from rich.table import Table

from src.runtime import app_service
from src.runtime.demo_runner import (
    build_database,
    collect_schema_overview,
    render_schema_overview,
)
from src.utils.paths import (
    DATABASE_DIR,
    DEFAULT_DB_PATH,
    DEFAULT_SCHEMA_PATH,
    RAW_DATA_DIR,
    ROOT_DIR,
)
from .actions import show_schema
from .data_quality import show_data_quality
from .sql_runner import run_sql_query

console = Console()


@dataclass
class AppState:
    data_dir: Path = RAW_DATA_DIR
    db_path: Path = DEFAULT_DB_PATH
    schema_path: Path = DEFAULT_SCHEMA_PATH
    schemas: Optional[Dict[str, Dict[str, Any]]] = None
    fks: Optional[List[Dict[str, Any]]] = None


def _list_csv_files(data_dir: Path) -> List[Path]:
    if not data_dir.exists():
        return []
    return sorted(data_dir.glob("*.csv"))


def _render_analysis_summary(
    schemas: Dict[str, Dict[str, Any]],
    fks: List[Dict[str, Any]],
) -> None:
    summary = Table(title="CSV Analysis Summary", show_header=True)
    summary.add_column("Table")
    summary.add_column("Columns")
    summary.add_column("PK")
    summary.add_column("Nullable cols")

    for table_name in sorted(schemas.keys()):
        schema = schemas[table_name] or {}
        columns = schema.get("columns", {}) or {}
        pk = schema.get("primary_key") or "-"
        nullable = sum(1 for meta in columns.values() if meta.get("nullable"))
        summary.add_row(table_name, str(len(columns)), str(pk), str(nullable))

    console.print(summary)

    if not fks:
        console.print("[yellow]No foreign key candidates detected.[/yellow]")
        return

    fk_table = Table(title="Foreign Key Candidates (top 10)", show_header=True)
    fk_table.add_column("From")
    fk_table.add_column("To")
    fk_table.add_column("Confidence")
    for fk in fks[:10]:
        frm = f"{fk.get('from_table')}.{fk.get('from_column')}"
        to = f"{fk.get('to_table')}.{fk.get('to_column')}"
        confidence = f"{fk.get('confidence', 0.0):.2f}"
        fk_table.add_row(frm, to, confidence)

    console.print(fk_table)
    if len(fks) > 10:
        console.print(f"... and {len(fks) - 10} more")


def select_data_dir(state: AppState) -> None:
    value = Prompt.ask("Path to CSV folder", default=str(state.data_dir))
    data_dir = Path(value).expanduser()

    if not data_dir.exists() or not data_dir.is_dir():
        console.print(f"[red]Folder not found:[/red] {data_dir}")
        return

    csv_files = _list_csv_files(data_dir)
    if not csv_files:
        console.print(f"[red]No CSV files found in:[/red] {data_dir}")
        return

    console.print(f"[green]Using CSV folder:[/green] {data_dir}")
    for csv_file in csv_files:
        console.print(f" - {csv_file.name}")

    state.data_dir = data_dir
    state.schemas = None
    state.fks = None


def analyze_data(state: AppState) -> None:
    csv_files = _list_csv_files(state.data_dir)
    if not csv_files:
        console.print("[red]No CSV files found. Select a folder first.[/red]")
        return

    console.print("[cyan]Analyzing CSV files...[/cyan]")
    try:
        schemas, fks = app_service.analyze(data_dir=state.data_dir)
    except Exception as exc:
        console.print(f"[red]Analysis failed:[/red] {exc}")
        return

    state.schemas = schemas
    state.fks = fks
    _render_analysis_summary(schemas, fks)


def build_database_flow(state: AppState) -> None:
    csv_files = _list_csv_files(state.data_dir)
    if not csv_files:
        console.print("[red]No CSV files found. Select a folder first.[/red]")
        return

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    if state.db_path.exists():
        if not Confirm.ask(f"Overwrite database at {state.db_path}?"):
            return

    if state.schema_path.exists():
        if not Confirm.ask(f"Overwrite schema file at {state.schema_path}?"):
            return

    console.print("[cyan]Building SQLite database...[/cyan]")
    try:
        build_database(
            data_dir=state.data_dir,
            db_path=state.db_path,
            schema_path=state.schema_path,
        )
    except Exception as exc:
        console.print(f"[red]Build failed:[/red] {exc}")
        return

    console.print(f"[green]Database ready:[/green] {state.db_path}")
    console.print(f"[green]Schema saved:[/green] {state.schema_path}")

    overview = collect_schema_overview(state.db_path)
    console.rule("[bold cyan]Schema Overview[/bold cyan]")
    console.print(render_schema_overview(overview))


def optimize_database(db_path: Path = DEFAULT_DB_PATH) -> None:
    if not db_path.exists():
        console.print("[red]Database not found. Build database first.[/red]")
        return

    if not Confirm.ask("Run ANALYZE and VACUUM on the database?", default=False):
        return

    with sqlite3.connect(db_path) as conn:
        conn.execute("ANALYZE;")
        conn.execute("VACUUM;")

    console.print("[green]Optimization complete.[/green]")


def _render_markdown_schema(
    db_path: Path,
    overview: List[Any],
) -> str:
    lines = [
        "# IRDBA schema overview",
        "",
        f"Source database: `{db_path}`",
        "",
    ]
    for table in overview:
        lines.append(f"## {table.name}")
        lines.append("")
        lines.append(f"- Rows: {table.row_count}")
        lines.append("")
        lines.append("| Column | Type | PK |")
        lines.append("| --- | --- | --- |")
        for col in table.columns:
            lines.append(
                f"| {col.name} | {col.col_type} | {'yes' if col.is_pk else ''} |"
            )
        lines.append("")

        if table.foreign_keys:
            lines.append("| FK column | References |")
            lines.append("| --- | --- |")
            for fk in table.foreign_keys:
                lines.append(
                    f"| {fk.from_column} | {fk.to_table}.{fk.to_column} |"
                )
            lines.append("")

    return "\n".join(lines)


def export_documentation(state: AppState) -> None:
    if not state.db_path.exists():
        console.print("[red]Database not found. Build database first.[/red]")
        return

    default_path = ROOT_DIR / "docs" / "schema_overview.md"
    value = Prompt.ask("Output path", default=str(default_path))
    output_path = Path(value).expanduser()

    overview = collect_schema_overview(state.db_path)
    markdown = _render_markdown_schema(state.db_path, overview)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")

    console.print(f"[green]Documentation saved:[/green] {output_path}")


def main_menu():
    state = AppState()
    while True:
        console.clear()
        console.rule("[bold cyan]IRDBA — Interactive Relational DB Builder[/bold cyan]")

        console.print(
            f"""
[bold]1.[/bold] Select CSV folder  [dim](current: {state.data_dir})[/dim]
[bold]2.[/bold] Analyze CSV data
[bold]3.[/bold] Build database
[bold]4.[/bold] Show schema
[bold]5.[/bold] Data quality report
[bold]6.[/bold] Run SQL queries
[bold]7.[/bold] Optimize database
[bold]8.[/bold] Export documentation
[bold]9.[/bold] Exit
"""
        )

        choice = Prompt.ask(
            "[bold yellow]Select an option[/bold yellow]",
            choices=[str(i) for i in range(1, 10)],
        )

        if choice == "9":
            console.print("[bold green]Goodbye.[/bold green]")
            break

        handle_choice(choice, state)


def handle_choice(choice: str, state: AppState):
    if choice == "1":
        select_data_dir(state)
    elif choice == "2":
        analyze_data(state)
    elif choice == "3":
        build_database_flow(state)
    elif choice == "4":
        show_schema(state.db_path, state.schema_path)
    elif choice == "5":
        show_data_quality(state.db_path)
    elif choice == "6":
        run_sql_query(state.db_path)
    elif choice == "7":
        optimize_database(state.db_path)
    elif choice == "8":
        export_documentation(state)
    else:
        console.print("[yellow]Unknown option.[/yellow]")

    input("\nPress Enter to return to menu...")
