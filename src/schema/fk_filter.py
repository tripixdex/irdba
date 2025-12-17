from typing import List, Dict, Any, Tuple


def _fk_identity(fk: Dict[str, Any]) -> Tuple:
    """
    Builds identity key for FK.
    Supports both column-level and table-level FK.
    """
    return (
        fk.get("from_table"),
        fk.get("from_column"),
        fk.get("to_table"),
        fk.get("to_column"),
    )


def normalize_foreign_keys(
    fks: List[Dict[str, Any]],
    confidence_threshold: float = 0.75,
) -> List[Dict[str, Any]]:
    """
    1. Remove weak FK hypotheses
    2. Resolve mirrored FK pairs by confidence
    3. Support table-level FK (no columns)
    """
    strong = [
        fk for fk in fks
        if fk.get("confidence", 0) >= confidence_threshold
    ]

    resolved = {}

    for fk in strong:
        key = _fk_identity(fk)
        mirror = (
            fk.get("to_table"),
            fk.get("to_column"),
            fk.get("from_table"),
            fk.get("from_column"),
        )

        if mirror in resolved:
            if fk["confidence"] > resolved[mirror]["confidence"]:
                resolved[key] = fk
                del resolved[mirror]
        else:
            resolved[key] = fk

    return list(resolved.values())
