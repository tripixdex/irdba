from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from src.schema.fk_graph import topological_sort_tables


_SAFE_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _q(ident: str) -> str:
    if _SAFE_IDENT.match(ident or ""):
        return ident
    return '"' + (ident or "").replace('"', '""') + '"'


def _pk_of(schema: Dict[str, Any]) -> Optional[str]:
    pk = schema.get("primary_key")
    if isinstance(pk, list):
        return pk[0] if pk else None
    if isinstance(pk, str):
        return pk
    return None


def generate_schema_ddl(
    schemas: Dict[str, Dict[str, Any]],
    fks: List[Dict[str, Any]],
) -> List[str]:
    """
    Returns list of SQLite-compatible CREATE TABLE statements.
    If incoming fks contain "signals", we treat them as candidates and calibrate before enforcement.
    """
    fks_in = fks or []
    use_calibration = any(isinstance(x, dict) and "signals" in x for x in fks_in)

    if use_calibration:
        from src.schema.fk_calibration import calibrate_foreign_keys
        fks_use = calibrate_foreign_keys(fks_in, schemas)
    else:
        fks_use = fks_in

    table_order = topological_sort_tables(list(schemas.keys()), fks_use)

    ddl: List[str] = []

    for table in table_order:
        schema = schemas[table]
        cols: Dict[str, Any] = schema.get("columns", {}) or {}
        pk = _pk_of(schema)

        lines: List[str] = []
        for col_name, meta in cols.items():
            m = meta or {}
            col_type = (m.get("type") or m.get("inferred_type") or "TEXT").upper()
            nullable = bool(m.get("nullable", False))
            frag = f"{_q(col_name)} {col_type}"
            if (pk and col_name == pk) or (not nullable):
                frag += " NOT NULL"
            lines.append(frag)

        if pk:
            lines.append(f"PRIMARY KEY ({_q(pk)})")

        # inline FKs (SQLite syntax) — DEFERRABLE to avoid load-order issues
        seen_fk = set()
        for fk in fks_use:
            ft = fk.get("from_table") or fk.get("src_table")
            fc = fk.get("from_column") or fk.get("src_column")
            tt = fk.get("to_table") or fk.get("ref_table")
            tc = fk.get("to_column") or fk.get("ref_column")
            if ft != table:
                continue
            if not (fc and tt and tc):
                continue
            if tt not in schemas:
                continue
            key = (fc, tt, tc)
            if key in seen_fk:
                continue
            seen_fk.add(key)

            lines.append(
                f"FOREIGN KEY ({_q(fc)}) REFERENCES {_q(tt)} ({_q(tc)}) DEFERRABLE INITIALLY DEFERRED"
            )

        stmt = f"CREATE TABLE {_q(table)} (\n  " + ",\n  ".join(lines) + "\n);"
        ddl.append(stmt)

    return ddl
