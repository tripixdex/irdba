from rich.console import Console

console = Console()


def info(message: str):
    console.print(f"[cyan]{message}[/cyan]")


def warning(message: str):
    console.print(f"[yellow]{message}[/yellow]")


def error(message: str):
    console.print(f"[red]{message}[/red]")
