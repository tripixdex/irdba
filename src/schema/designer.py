from typing import Dict, Any


def choose_primary_key(pk_candidates: Dict[str, Dict[str, Any]]) -> str:
    """
    Choose primary key based on highest score.
    """
    if not pk_candidates:
        raise ValueError("No primary key candidates found")

    return max(pk_candidates.items(), key=lambda item: item[1]["score"])[0]


def design_table_schema(
    table_name: str,
    profile: Dict[str, Any],
    pk_candidates: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Design logical table schema from profiling results.
    """
    primary_key = choose_primary_key(pk_candidates)

    columns = {}

    for field, stats in profile["columns"].items():
        columns[field] = {
            "type": stats["type"],
            "nullable": stats["nullable"],
        }

    return {
        "table_name": table_name,
        "primary_key": primary_key,
        "columns": columns,
    }
