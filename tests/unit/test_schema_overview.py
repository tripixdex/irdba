import sqlite3
from pathlib import Path

from src.runtime.demo_runner import (
    ForeignKeyInfo,
    collect_schema_overview,
    render_schema_overview,
)


def test_collect_schema_overview_reports_fk(tmp_path: Path):
    db_path = tmp_path / "demo.sqlite"

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")

    conn.execute(
        "CREATE TABLE parent (id INTEGER PRIMARY KEY, name TEXT NOT NULL);"
    )
    conn.execute(
        """
        CREATE TABLE child (
            id INTEGER PRIMARY KEY,
            parent_id INTEGER NOT NULL,
            label TEXT,
            FOREIGN KEY(parent_id) REFERENCES parent(id)
        );
        """
    )

    conn.executemany(
        "INSERT INTO parent (id, name) VALUES (?, ?);",
        [(1, "alpha"), (2, "beta")],
    )
    conn.execute(
        "INSERT INTO child (id, parent_id, label) VALUES (1, 1, 'row');"
    )
    conn.commit()
    conn.close()

    overview = collect_schema_overview(db_path)
    table_names = [t.name for t in overview]
    assert table_names == sorted(table_names)

    child = next(t for t in overview if t.name == "child")
    assert child.row_count == 1
    assert any(col.is_pk and col.name == "id" for col in child.columns)
    assert child.foreign_keys == [
        ForeignKeyInfo(
            from_column="parent_id",
            to_table="parent",
            to_column="id",
        )
    ]

    rendered = render_schema_overview(overview)
    assert "Table: child" in rendered
    child_block = next(
        block for block in rendered.split("\n\n") if block.startswith("Table: child")
    )
    assert "Foreign keys: not enforced" not in child_block
