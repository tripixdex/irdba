from typing import Dict, Any, List


def detect_foreign_key_candidates(
    table_name: str,
    schema: Dict[str, Any],
    cardinality: Dict[str, float],
) -> List[Dict[str, Any]]:
    """
    Detect foreign key candidates inside a table schema.
    """
    pk = schema["primary_key"]
    fk_candidates = []

    for field, col in schema["columns"].items():
        if field == pk:
            continue

        if not field.lower().endswith("id"):
            continue

        if cardinality.get(field, 1.0) >= 1.0:
            continue

        if col["type"] != "INTEGER":
            continue

        fk_candidates.append(
            {
                "table": table_name,
                "column": field,
                "cardinality": cardinality[field],
            }
        )

    return fk_candidates
