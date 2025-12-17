from typing import Dict, List
from difflib import SequenceMatcher


def _name_similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def detect_foreign_keys(
    schemas: Dict[str, dict],
    profiles: Dict[str, dict],
) -> List[dict]:
    """
    Detect foreign key candidates between tables.

    Returns list of dicts with strict contract:
    {
        from_table,
        from_column,
        to_table,
        to_column,
        confidence,
        reason,
        signals,
    }
    """

    fks: List[dict] = []

    for from_table, from_schema in schemas.items():
        for to_table, to_schema in schemas.items():
            if from_table == to_table:
                continue

            from_profile = profiles[from_table]
            to_profile = profiles[to_table]

            for from_col, from_col_meta in from_schema["columns"].items():
                for to_col, to_col_meta in to_schema["columns"].items():

                    # --- TYPE CHECK ---
                    if from_col_meta["type"] != to_col_meta["type"]:
                        continue

                    # --- SIGNALS ---
                    name_sim = _name_similarity(from_col, to_col)

                    from_values = set(
                        v
                        for v in from_profile["columns"][from_col]["sample"]
                        if v is not None
                    )
                    to_values = set(
                        v
                        for v in to_profile["columns"][to_col]["sample"]
                        if v is not None
                    )

                    if not from_values or not to_values:
                        value_overlap = 0.0
                    else:
                        value_overlap = len(from_values & to_values) / max(
                            len(from_values), 1
                        )

                    cardinality_match = (
                        1.0
                        if to_col == to_schema.get("primary_key")
                        else 0.0
                    )

                    signals = {
                        "name_similarity": round(name_sim, 3),
                        "type_match": 1.0,
                        "cardinality_match": round(cardinality_match, 3),
                        "value_overlap": round(value_overlap, 3),
                    }

                    # --- CONFIDENCE ---
                    confidence = round(
                        0.4 * name_sim
                        + 0.2 * cardinality_match
                        + 0.4 * value_overlap,
                        3,
                    )

                    if confidence <= 0:
                        continue

                    # --- REASONS ---
                    reasons = [
                        f"name similarity: {name_sim:.2f}",
                        "type match",
                        f"cardinality match: {cardinality_match:.2f}",
                        f"value overlap: {value_overlap:.2%}",
                    ]

                    fk = {
                        "from_table": from_table,
                        "from_column": from_col,
                        "to_table": to_table,
                        "to_column": to_col,
                        "confidence": confidence,
                        "reason": reasons,
                        "signals": signals,
                    }

                    fks.append(fk)

    return fks
