from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple


def _pk_of(schema: Dict[str, Any]) -> Optional[str]:
    pk = schema.get("primary_key")
    if isinstance(pk, list):
        return pk[0] if pk else None
    if isinstance(pk, str):
        return pk
    return None


def calibrate_foreign_keys(
    fks: List[Dict[str, Any]],
    schemas: Dict[str, Dict[str, Any]],
    *,
    min_confidence: float = 0.60,
    min_value_overlap: float = 0.80,
    min_distinct_coverage: float = 0.85,
) -> List[Dict[str, Any]]:
    """
    Convert candidates -> calibrated list suitable for DDL enforcement.
    Key idea: keep the best FK per (from_table, from_column), require:
      - target column is PK
      - strong value overlap
      - strong distinct coverage (filters low-cardinality "region_id" noise)
    """
    if not fks:
        return []

    pk_map: Dict[str, Optional[str]] = {t: _pk_of(s) for t, s in (schemas or {}).items()}

    best: Dict[Tuple[str, str], Dict[str, Any]] = {}

    for fk in fks:
        from_table = fk.get("from_table") or fk.get("src_table")
        from_column = fk.get("from_column") or fk.get("src_column")
        to_table = fk.get("to_table") or fk.get("ref_table")
        to_column = fk.get("to_column") or fk.get("ref_column")

        if not (from_table and from_column and to_table and to_column):
            continue
        if from_table == to_table:
            continue

        # enforce only to PK columns
        to_pk = pk_map.get(to_table)
        if not to_pk or to_column != to_pk:
            continue

        # don't create FK from PK->PK
        from_pk = pk_map.get(from_table)
        if from_pk and from_column == from_pk:
            continue

        signals = fk.get("signals") or {}
        conf = float(fk.get("confidence", 0.0) or 0.0)
        overlap = float(signals.get("value_overlap", 0.0) or 0.0)

        # if signals are missing (older tests), be permissive
        distinct_cov = float(signals.get("distinct_coverage", 1.0) or 1.0)

        if conf < min_confidence:
            continue
        if overlap < min_value_overlap:
            continue
        if distinct_cov < min_distinct_coverage:
            continue

        key = (from_table, from_column)
        prev = best.get(key)
        if prev is None or float(prev.get("confidence", 0.0) or 0.0) < conf:
            best[key] = fk

    out: List[Dict[str, Any]] = []
    seen: set[Tuple[str, str, str, str]] = set()

    for fk in best.values():
        from_table = fk.get("from_table") or fk.get("src_table")
        from_column = fk.get("from_column") or fk.get("src_column")
        to_table = fk.get("to_table") or fk.get("ref_table")
        to_column = fk.get("to_column") or fk.get("ref_column")

        k = (from_table, from_column, to_table, to_column)
        if k in seen:
            continue
        seen.add(k)

        normalized = {
            "from_table": from_table,
            "from_column": from_column,
            "to_table": to_table,
            "to_column": to_column,
            "confidence": float(fk.get("confidence", 0.0) or 0.0),
            "reason": fk.get("reason", []),
            "signals": fk.get("signals", {}) or {},
            # aliases
            "src_table": from_table,
            "src_column": from_column,
            "ref_table": to_table,
            "ref_column": to_column,
        }
        out.append(normalized)

    out.sort(key=lambda x: x.get("confidence", 0.0), reverse=True)
    return out
