import re
from pathlib import Path
from rich.console import Console

from src.utils.paths import DEFAULT_SCHEMA_PATH

console = Console()

FK_PATTERN = re.compile(
    r'FOREIGN KEY\("(?P<from_col>[^"]+)"\)\s+REFERENCES\s+"(?P<to_table>[^"]+)"\("(?P<to_col>[^"]+)"\)',
    re.IGNORECASE,
)


def show_relationships(schema_path: Path = DEFAULT_SCHEMA_PATH):
    if not schema_path.exists():
        console.print("[red]Schema file not found.[/red]")
        return

    sql = schema_path.read_text(encoding="utf-8")
    lines = sql.splitlines()

    current_table = None
    relations = []

    for line in lines:
        if line.startswith("CREATE TABLE"):
            current_table = re.findall(r'"([^"]+)"', line)[0]

        match = FK_PATTERN.search(line)
        if match and current_table:
            relations.append(
                (
                    current_table,
                    match.group("from_col"),
                    match.group("to_table"),
                    match.group("to_col"),
                )
            )

    if not relations:
        console.print("[yellow]No relationships detected.[/yellow]")
        return

    console.rule("[bold cyan]Detected Relationships[/bold cyan]")
    for frm, col, to, to_col in relations:
        console.print(
            f"[bold]{frm}.{col}[/bold]  →  [green]{to}.{to_col}[/green]"
        )
