# IRDBA agent instructions (Codex)

## Goal
Deliver a polished terminal-first application that:
1) builds and fills a SQLite DB from user-provided CSV files (Python path),
2) provides schema/ER and data introspection,
3) provides an interactive SQL runner,
4) provides a C implementation for DB creation + a test query (SQLite C API).

## Non-negotiables
- Terminal UX only: clear prompts, safe defaults, verbose confirmations.
- Keep architecture clean; no hacks; modular code.
- Add/keep tests. CI must stay green.
- Avoid committing runtime artifacts: venv/, *.db, *.sqlite, __pycache__.
- Python: prefer stdlib + well-established libs already in repo.
- C: compile via Makefile/CMake; must run on macOS arm64 and in CI (Linux) where possible.

## How to run locally
- Run menu: `make run`
- Run tests: `make test`

## Repo structure
- Python entry: `src/cli/menu.py` (current)
- Schema/DB logic: `src/db/*`, `src/schema/*`
- Tests: `tests/*`
- C runtime: `c_runtime/*`

## Change policy
- Each PR: one cohesive change with tests and docs updates.
- Prefer small PRs: 100–400 LOC net change.
- Keep backward compatibility for existing CLI commands unless explicitly refactoring.

## Deliverables checklist
- CLI: import CSVs -> generate schema -> create sqlite -> load data
- CLI: show schema (tables/columns/PK/FK), optionally ascii ER graph
- CLI: SQL REPL with history, pretty output
- C: build + run (create/load or at least connect) + sample query output
- Docs: README updated with exact commands, demo script for presentation
