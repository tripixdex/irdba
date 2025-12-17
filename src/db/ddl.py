from typing import Dict, Any, List


def generate_create_table(schema: Dict[str, Any], foreign_keys: List[Dict[str, Any]]) -> str:
    table = schema["table_name"]
    pk = schema["primary_key"]
    columns = schema["columns"]

    lines = []

    for name, col in columns.items():
        col_def = f'"{name}" {col["type"]}'
        if name == pk:
            col_def += " PRIMARY KEY"
        if not col["nullable"]:
            col_def += " NOT NULL"
        lines.append(col_def)

    # Add foreign keys for this table
    for fk in foreign_keys:
        if fk["from_table"] == table:
            lines.append(
                f'FOREIGN KEY("{fk["from_column"]}") '
                f'REFERENCES "{fk["to_table"]}"("{fk["to_column"]}")'
            )

    body = ",\n  ".join(lines)

    return f'CREATE TABLE IF NOT EXISTS "{table}" (\n  {body}\n);'


def generate_schema_sql(
    schemas: Dict[str, Dict[str, Any]],
    relations: List[Dict[str, Any]],
) -> str:
    statements = []
    for table in schemas:
        stmt = generate_create_table(schemas[table], relations)
        statements.append(stmt)
    return "\n\n".join(statements)
