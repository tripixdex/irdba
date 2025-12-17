from rich.console import Console
from rich.prompt import Prompt

from .actions import show_schema
from .relationships import show_relationships
from .sql_runner import run_sql_query
from .data_quality import show_data_quality

console = Console()


def main_menu():
    while True:
        console.clear()
        console.rule("[bold cyan]IRDBA — Interactive Relational DB Builder[/bold cyan]")

        console.print(
            """
[bold]1.[/bold] Load CSV files
[bold]2.[/bold] Analyze data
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

        handle_choice(choice)


def handle_choice(choice: str):
    if choice == "4":
        show_schema()
    elif choice == "5":
        show_data_quality()
    elif choice == "6":
        run_sql_query()
    elif choice == "7":
        show_relationships()
    else:
        console.print(
            f"[italic]Option {choice} selected. Functionality will be implemented next.[/italic]"
        )

    input("\nPress Enter to return to menu...")
