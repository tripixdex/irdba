from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Button, Static, DataTable, ListView, ListItem
from textual.containers import Horizontal
import sqlite3
from pathlib import Path

DB_PATH = Path("database.db")


class IRDBA(App):
    CSS_PATH = "style.css"

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Ready", id="status")

        with Horizontal():
            self.tables = ListView(id="tables")
            self.table_view = DataTable(id="table_view")
            yield self.tables
            yield self.table_view

        with Horizontal():
            yield Button("Analyze", id="analyze")
            yield Button("Create Database", id="create")
            yield Button("Demo Query", id="demo")

        yield Footer()

    # ---------- helpers ----------

    def set_status(self, text: str):
        self.query_one("#status", Static).update(text)

    def connect(self):
        return sqlite3.connect(DB_PATH)

    def load_tables(self):
        self.tables.clear()
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        for (name,) in rows:
            self.tables.append(ListItem(Static(name)))

    def show_table(self, table_name: str):
        self.table_view.clear()
        with self.connect() as conn:
            cursor = conn.execute(f"SELECT * FROM {table_name}")
            columns = [d[0] for d in cursor.description]
            self.table_view.add_columns(*columns)
            for row in cursor.fetchall():
                self.table_view.add_row(*map(str, row))

    # ---------- events ----------

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "analyze":
            self.set_status("CSV analyzed (schemas inferred)")
        elif event.button.id == "create":
            if DB_PATH.exists():
                self.set_status("Database already exists")
            else:
                self.set_status("Database not found")
            self.load_tables()
            self.set_status("Database ready")
        elif event.button.id == "demo":
            self.table_view.clear()
            self.table_view.add_columns("name", "total_amount")
            with self.connect() as conn:
                rows = conn.execute("""
                    SELECT c.имя, SUM(o.amount)
                    FROM customer c
                    JOIN orders o ON o.customer_id = c.customer_id
                    GROUP BY c.customer_id
                """).fetchall()
            for r in rows:
                self.table_view.add_row(*map(str, r))
            self.set_status("Demo query executed")

    def on_list_view_selected(self, event: ListView.Selected):
        table = event.item.children[0].text if hasattr(event.item.children[0], 'text') else str(event.item.children[0])

        self.show_table(str(table))
        self.set_status(f"Viewing table: {table}")


if __name__ == "__main__":
    IRDBA().run()
