import csv
from pathlib import Path
from typing import Dict, Any, List


_ALLOWED_DELIMITERS = ";,\t"


def infer_logical_type(values: List[str]) -> str:
    # values must be normalized to non-empty strings
    if not values:
        return "text"

    try:
        for v in values:
            int(v)
        return "integer"
    except (ValueError, TypeError):
        return "text"


def logical_to_sql_type(logical_type: str) -> str:
    return {
        "integer": "INTEGER",
        "text": "TEXT",
    }.get(logical_type, "TEXT")


def _detect_delimiter(sample_text: str) -> str:
    sample_text = sample_text or ""
    try:
        dialect = csv.Sniffer().sniff(sample_text, delimiters=_ALLOWED_DELIMITERS)
        if dialect.delimiter in _ALLOWED_DELIMITERS:
            return dialect.delimiter
    except Exception:
        pass

    # fallback: cheap heuristics
    if ";" in sample_text:
        return ";"
    if "," in sample_text:
        return ","
    if "\t" in sample_text:
        return "\t"

    raise ValueError("Cannot detect CSV delimiter. Expected one of: ';' ',' or TAB.")


def profile_csv(csv_path: Path) -> Dict[str, Any]:
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        sample_text = f.read(8192)
        if not sample_text.strip():
            raise ValueError(f"{csv_path.name}: empty CSV file")

        delimiter = _detect_delimiter(sample_text)
        f.seek(0)

        reader = csv.DictReader(f, delimiter=delimiter)

        # IMPORTANT: access fieldnames while file is open
        raw_fieldnames = reader.fieldnames or []
        fieldnames = [(fn or "").strip() for fn in raw_fieldnames]

        if not fieldnames or any(not fn for fn in fieldnames):
            raise ValueError(f"{csv_path.name}: missing/empty header row")

        # Basic header validation to catch wrong delimiter (# etc.)
        forbidden = {"#"}
        for fn in fieldnames:
            if any(ch in fn for ch in forbidden):
                raise ValueError(
                    f"{csv_path.name}: invalid header {fn!r} (looks like wrong delimiter)"
                )

        rows: List[Dict[str, str]] = []
        for row in reader:
            # If a row has more fields than header, DictReader may store them under key None
            if None in row:
                raise ValueError(f"{csv_path.name}: row has more columns than header (malformed CSV)")

            cleaned: Dict[str, str] = {}
            for k, v in row.items():
                if k is None:
                    continue
                cleaned[k] = "" if v is None else str(v).strip()
            rows.append(cleaned)

    row_count = len(rows)

    columns: Dict[str, Dict[str, Any]] = {}
    for col in fieldnames:
        values = [r.get(col, "") for r in rows]

        nulls = sum(1 for v in values if v == "" or v is None)
        non_null_values = [v for v in values if v not in ("", None)]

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
            "inferred_type": logical_type,   # backward contract
            "type": sql_type,
        }

    cardinality = {col: (stats["unique_count"] / row_count if row_count else 0)
                   for col, stats in columns.items()}

    return {
        "file": csv_path.name,
        "row_count": row_count,
        "column_count": len(fieldnames),
        "delimiter": delimiter,
        "columns": columns,
        "rows": rows,
        "cardinality": cardinality,
    }
