from typing import Dict, List, Any


def generate_schema_ddl(
    schemas: Dict[str, Dict[str, Any]],
    foreign_keys: List[Dict[str, Any]],
) -> List[str]:
    ddl: List[str] = []

    # --- CREATE TABLE ---
    for table_name, schema in schemas.items():
        lines = []

        for col, meta in schema["columns"].items():
            line = f"  {col} {meta['type']}"
            if not meta["nullable"]:
                line += " NOT NULL"
            lines.append(line)

        pk = schema.get("primary_key")
        if pk:
            lines.append(f"  PRIMARY KEY ({pk})")

        stmt = (
            f"CREATE TABLE {table_name} (\n"
            + ",\n".join(lines)
            + "\n);"
        )

        ddl.append(stmt)

    # --- FOREIGN KEYS ---
    for fk in foreign_keys:
        stmt = (
            f"ALTER TABLE {fk['from_table']} "
            f"ADD CONSTRAINT fk_{fk['from_table']}_{fk['from_column']} "
            f"FOREIGN KEY ({fk['from_column']}) "
            f"REFERENCES {fk['to_table']} ({fk['to_column']});"
        )
        ddl.append(stmt)

    return ddl
