from typing import Dict, Any


def detect_primary_key_candidates(profile: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """
    Detect primary key candidates based on profiling statistics.
    """
    candidates: Dict[str, Dict[str, Any]] = {}

    for column, stats in profile["columns"].items():
        score = 0
        reasons = []

        no_nulls = not stats["nullable"]
        if no_nulls:
            score += 1
            reasons.append("no nulls")

        unique = stats["unique"]
        if unique:
            score += 1
            reasons.append("unique")

        inferred_type = stats.get("inferred_type", "").lower()
        integer = inferred_type == "integer"
        if integer:
            score += 1
            reasons.append("integer")

        if score > 0:
            candidates[column] = {
                "score": score,
                "reason": ", ".join(reasons),
                "unique": unique,
                "no_nulls": no_nulls,
                "integer": integer,
            }

    return candidates

def calculate_cardinality(profile: Dict[str, Any]) -> Dict[str, float]:
    """
    Calculate cardinality for each column:
    cardinality = unique_non_null_values / row_count
    """
    rows = profile["rows"]
    row_count = len(rows)

    if row_count == 0:
        return {}

    result: Dict[str, float] = {}

    for column in profile["columns"].keys():
        values = [row[column] for row in rows if row[column] != ""]
        if not values:
            result[column] = 0.0
            continue

        unique_count = len(set(values))
        result[column] = unique_count / row_count

    return result