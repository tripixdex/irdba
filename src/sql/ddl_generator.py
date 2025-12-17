from typing import Dict, Any


def generate_create_table_sql(schema: Dict[str, Any]) -> str:
    table = schema["table"]
    columns = schema["columns"]
    primary_key = schema.get("primary_key", [])
    foreign_keys = schema.get("foreign_keys", [])

    lines = []

    for name, meta in columns.items():
        line = f"{name} {meta['type']}"
        if not meta.get("nullable", True):
            line += " NOT NULL"
        lines.append(line)

    if primary_key:
        lines.append(f"PRIMARY KEY ({', '.join(primary_key)})")

    for fk in foreign_keys:
        lines.append(
            f"FOREIGN KEY ({fk['column']}) "
            f"REFERENCES {fk['ref_table']}({fk['ref_column']})"
        )

    body = ",\n    ".join(lines)

    sql = f"CREATE TABLE {table} (\n    {body}\n);"

    return sql
