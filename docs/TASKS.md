# IRDBA backlog (execute in order)

## P0 — Demo-ready basics
1. Add `scripts/demo.sh` that:
   - imports CSVs from `data/raw`
   - prints schema overview
   - runs 3 sample SQL queries
   - exits with non-zero on failure
2. Ensure CLI has deterministic output (stable ordering of tables/columns).
3. Add `docs/WEB_DEMO.md` with exact steps for a 3–5 minute live demo.

## P1 — Better UX and introspection
4. Add command: `schema` to print tables, columns, PK, FK, row counts.
5. Add command: `stats` to show null %, distinct %, min/max for numeric columns.
6. Improve SQL runner: multiline, `.tables`, `.schema`, `.exit`.

## P2 — Robust CSV -> schema
7. Improve type inference (int/float/bool/date/text) with confidence scoring.
8. Better PK/FK detection: candidate keys, referential checks, threshold config.
9. Add indexing recommendations and optional `optimize` command.

## P3 — C implementation requirement
10. Provide C program using SQLite C API:
    - open DB
    - run a test query
    - print results
    - build instructions + Makefile target `make c-run`

## P4 — Packaging and distribution
11. Provide `make install` (optional) and `python -m pip install -e .`
12. Add versioning and `--version`, `--help` polish.

Each task must include:
- tests (where applicable)
- docs update
- CI stays green
