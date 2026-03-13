from __future__ import annotations

from typing import Any, Dict, List, Optional


def _score(v: Any) -> float:
    if isinstance(v, dict):
        # поддерживаем разные имена метрики
        return float(v.get("score") or v.get("confidence") or v.get("pk_score") or 0.0)
    if isinstance(v, (int, float)):
        return float(v)
    return 0.0


def _normalize_pk_candidates(pk_candidates: Any) -> List[str]:
    """
    Поддерживаем форматы pk_candidates:
      - "id"
      - ["id", ...]
      - {"column": "id"} / {"name": "id"}
      - [{"column": "id"}, ...]
      - {"id": {"score": 0.99}, "other": {"score": 0.12}, ...}   <-- важно
    """
    if not pk_candidates:
        return []

    if isinstance(pk_candidates, str):
        return [pk_candidates]

    if isinstance(pk_candidates, (list, tuple)):
        out: List[str] = []
        for item in pk_candidates:
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict):
                c = item.get("column") or item.get("name")
                if isinstance(c, str) and c:
                    out.append(c)
        return out

    if isinstance(pk_candidates, dict):
        # формат одиночного кандидата
        if "column" in pk_candidates or "name" in pk_candidates:
            c = pk_candidates.get("column") or pk_candidates.get("name")
            return [c] if isinstance(c, str) and c else []

        # формат мэппинга: {col -> meta/score}
        items = []
        for k, v in pk_candidates.items():
            if isinstance(k, str) and k:
                items.append((k, _score(v)))
        items.sort(key=lambda kv: kv[1], reverse=True)
        return [k for k, _ in items]

    return []


def design_table_schema(
    table_name: str,
    profile: Dict[str, Any],
    pk_candidates: Any,
) -> Dict[str, Any]:
    cols_profile = (profile or {}).get("columns", {}) or {}
    columns: Dict[str, Dict[str, Any]] = {}

    for col_name, meta in cols_profile.items():
        m = meta or {}
        inferred_type = m.get("type") or m.get("inferred_type") or "TEXT"
        nullable = bool(m.get("nullable", False) or m.get("has_nulls", False))
        columns[col_name] = {"type": inferred_type, "nullable": nullable}

    pk_list = [c for c in _normalize_pk_candidates(pk_candidates) if c in columns]
    primary_key: Optional[str] = pk_list[0] if pk_list else None

    # PK всегда NOT NULL
    if primary_key and primary_key in columns:
        columns[primary_key]["nullable"] = False

    return {
        "table_name": table_name,
        "columns": columns,
        "primary_key": primary_key,  # строка, как ожидают тесты
    }
