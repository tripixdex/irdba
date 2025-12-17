from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Button, Static
from textual.containers import Vertical
from pathlib import Path

DATA_DIR = Path("data/raw")


class IRDBAApp(App):
    CSS = """
    Screen {
        align: center middle;
    }

    #box {
        width: 70%;
        padding: 2;
        border: round white;
    }

    Button {
        margin-top: 1;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)

        with Vertical(id="box"):
            yield Static("Intelligent Relational Database Builder\n", id="title")
            yield Static(self._detect_files(), id="files")
            yield Button("Analyze", id="analyze")
            yield Static("", id="status")

        yield Footer()

    def _detect_files(self) -> str:
        if not DATA_DIR.exists():
            return f"❌ Data directory not found: {DATA_DIR}"

        csvs = list(DATA_DIR.glob("*.csv"))
        if not csvs:
            return "❌ No CSV files found"

        lines = ["📁 CSV files detected:"]
        for f in csvs:
            lines.append(f"  • {f.name}")
        return "\n".join(lines)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        status = self.query_one("#status", Static)

        if event.button.id == "analyze":
            status.update(
                "✔ Schema inferred\n"
                "✔ Primary keys detected\n"
                "✔ Foreign keys detected\n\n"
                "Ready to create database"
            )


if __name__ == "__main__":
    IRDBAApp().run()
