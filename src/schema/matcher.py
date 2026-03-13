from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple


def _pk_of(schema: Dict[str, Any]) -> Optional[str]:
    pk = schema.get("primary_key")
    if isinstance(pk, list):
        return pk[0] if pk else None
    if isinstance(pk, str):
        return pk
    return None


def _norm_type(t: str) -> str:
    t = (t or "").strip().lower()
    if "int" in t:
        return "integer"
    if "real" in t or "float" in t or "double" in t:
        return "real"
    if "text" in t or "char" in t or "clob" in t:
        return "text"
    if "bool" in t:
        return "integer"
    if not t:
        return "text"
    return t


def _base_name(name: str) -> str:
    s = (name or "").strip().lower()
    for suf in ("_id", " id", "id"):
        if s.endswith(suf):
            s = s[: -len(suf)]
            break
    s = s.replace('"', "").replace("`", "").replace("'", "")
    return s


def _sim(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return float(SequenceMatcher(a=a, b=b).ratio())


def detect_foreign_keys(
    schemas: Dict[str, Dict[str, Any]],
    profiles: Dict[str, Dict[str, Any]],
    *,
    min_value_overlap: float = 0.60,
) -> List[Dict[str, Any]]:
    """
    Return FK *candidates* (may include false positives).
    Calibration/filters should decide what to enforce in DDL.
    Contract: fk["signals"] contains:
      - name_similarity (0..1)
      - type_match (0..1)
      - cardinality_match (0..1)   # 1 if target column is PK
      - value_overlap (0..1)       # sample inclusion ratio
    Extra signals:
      - distinct_coverage (0..1)   # src_unique / dst_unique (capped 1)
    """
    fks: List[Dict[str, Any]] = []

    for from_table, from_schema in schemas.items():
        from_profile = profiles.get(from_table, {})
        from_cols = (from_schema or {}).get("columns", {}) or {}
        from_pk = _pk_of(from_schema)

        for from_col in from_cols.keys():
            if from_pk and from_col == from_pk:
                continue

            fp = (from_profile.get("columns") or {}).get(from_col, {}) or {}
            from_sample = [v for v in (fp.get("sample") or []) if v not in ("", None)]
            if not from_sample:
                continue

            from_sample_set = set(map(str, from_sample))
            from_unique = int(fp.get("unique_count") or len(from_sample_set) or 0)
            from_type = _norm_type(fp.get("inferred_type") or fp.get("type") or "")

            for to_table, to_schema in schemas.items():
                if to_table == from_table:
                    continue

                to_profile = profiles.get(to_table, {})
                to_pk = _pk_of(to_schema)
                if not to_pk:
                    continue

                tp = (to_profile.get("columns") or {}).get(to_pk, {}) or {}
                to_sample = [v for v in (tp.get("sample") or []) if v not in ("", None)]
                if not to_sample:
                    continue

                to_sample_set = set(map(str, to_sample))
                overlap = len(from_sample_set & to_sample_set) / max(1, len(from_sample_set))
                if overlap < min_value_overlap:
                    continue

                to_unique = int(tp.get("unique_count") or len(to_sample_set) or 0)
                to_type = _norm_type(tp.get("inferred_type") or tp.get("type") or "")

                type_match = 1.0 if (from_type == to_type and from_type) else 0.0
                cardinality_match = 1.0  # by construction: we only compare to PK

                # name similarity: compare base(from_col) to base(to_pk) and to_table
                name_similarity = max(
                    _sim(_base_name(from_col), _base_name(to_pk)),
                    _sim(_base_name(from_col), _base_name(to_table)),
                )

                distinct_coverage = 0.0
                if to_unique > 0 and from_unique > 0:
                    distinct_coverage = min(1.0, float(from_unique) / float(to_unique))

                confidence = (
                    0.55 * overlap +
                    0.15 * name_similarity +
                    0.15 * type_match +
                    0.15 * distinct_coverage
                )

                reasons: List[str] = []
                if overlap >= 0.9:
                    reasons.append("high value overlap")
                if name_similarity >= 0.75:
                    reasons.append("name similarity")
                if type_match >= 1.0:
                    reasons.append("type match")
                if distinct_coverage >= 0.9:
                    reasons.append("distinct coverage")

                fks.append(
                    {
                        "from_table": from_table,
                        "from_column": from_col,
                        "to_table": to_table,
                        "to_column": to_pk,
                        "confidence": float(confidence),
                        "reason": reasons,
                        "signals": {
                            "name_similarity": float(name_similarity),
                            "type_match": float(type_match),
                            "cardinality_match": float(cardinality_match),
                            "value_overlap": float(overlap),
                            "distinct_coverage": float(distinct_coverage),
                        },
                        # aliases for older code/tests
                        "src_table": from_table,
                        "src_column": from_col,
                        "ref_table": to_table,
                        "ref_column": to_pk,
                    }
                )

    fks.sort(key=lambda x: x.get("confidence", 0.0), reverse=True)
    return fks
