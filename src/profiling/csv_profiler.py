import csv
from pathlib import Path
from typing import Dict, Any, List


def infer_logical_type(values: List[str]) -> str:
    if not values:
        return "text"

    try:
        for v in values:
            int(v)
        return "integer"
    except ValueError:
        return "text"


def logical_to_sql_type(logical_type: str) -> str:
    return {
        "integer": "INTEGER",
        "text": "TEXT",
    }.get(logical_type, "TEXT")


def profile_csv(csv_path: Path) -> Dict[str, Any]:
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        sample_text = f.read(2048)
        f.seek(0)

        delimiter = ";" if ";" in sample_text else ","
        reader = csv.DictReader(f, delimiter=delimiter)
        rows = list(reader)

    row_count = len(rows)
    fieldnames = reader.fieldnames or []

    columns: Dict[str, Dict[str, Any]] = {}

    for col in fieldnames:
        values = [row[col] for row in rows]

        nulls = sum(1 for v in values if v == "")
        non_null_values = [v for v in values if v != ""]

        logical_type = infer_logical_type(non_null_values)
        sql_type = logical_to_sql_type(logical_type)

        unique_count = len(set(non_null_values))
        nullable = nulls > 0
        null_percent = nulls / row_count if row_count else 0

        columns[col] = {
            "nullable": nullable,
            "nulls": nulls,
            "null_percent": null_percent,
            "unique": unique_count == len(non_null_values),
            "unique_count": unique_count,
            "sample": non_null_values[:20],
            # === CONTRACT ===
            "logical_type": logical_type,
            "inferred_type": logical_type,   # ← BACKWARD CONTRACT
            "type": sql_type,
        }

    cardinality = {}
    for col, stats in columns.items():
        cardinality[col] = stats["unique_count"] / row_count if row_count else 0

    return {
        "file": csv_path.name,
        "row_count": row_count,
        "column_count": len(fieldnames),
        "delimiter": delimiter,
        "columns": columns,
        "rows": rows,
        "cardinality": cardinality,
    }
