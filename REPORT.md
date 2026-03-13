# TL;DR
- Repo is a Python CLI + Streamlit web UI + C runtime for building SQLite DBs from CSVs; implemented in code but not run here (Evidence: `README.md:1-60`, `src/cli/menu.py:107-257`, `webui/app.py:22-217`, `c_runtime/main.c:200-377`).
- Working tree is dirty with many modified/deleted/untracked files; audit reflects current state, not a clean checkout (Command output: `git status -sb` -> `## fix/sqlite-ddl-fks` plus multiple `M/D/??` entries).
- Xcode is installed, but CoreSimulator is not responding; `simctl` failed, so simulator-dependent checks are blocked (Command output: `xcodebuild -version` -> `Xcode 16.4`, `xcrun simctl list devices available` -> CoreSimulatorService connection invalid error).
- No iOS project/workspace detected, so schemes/targets/deployment targets/bundle IDs are UNKNOWN (Command output: `rg --files -g '*.xcodeproj'` -> no output).
- A SQLite DB file is tracked in git (`database/irdba.sqlite`), which is a runtime artifact risk (Command output: `rg --files -g '*.sqlite'` -> `database/irdba.sqlite`).

# What this repo is
- A terminal-first Python CLI that profiles CSVs, infers schema/keys, builds SQLite, and offers schema/SQL workflows (Evidence: `README.md:3-12`, `src/cli/menu.py:85-257`, `src/runtime/app_service.py:18-55`).
- A Streamlit web UI for upload/build/schema/SQL exploration using the same runtime (Evidence: `README.md:55-56`, `webui/app.py:22-217`).
- A C runtime that loads CSVs into SQLite and runs a sample query (Evidence: `README.md:42-47`, `c_runtime/main.c:200-377`).

# Repo snapshot
- Repo root: `/Users/vladgurov/desktop/study/data_base/irdba` (Command output: `pwd` -> `/Users/vladgurov/desktop/study/data_base/irdba`).
- Git status: dirty working tree with many modified/deleted/untracked files (Command output: `git status -sb` -> `## fix/sqlite-ddl-fks` plus multiple `M/D/??` entries).
- Last commit: `a4e6a334 Merge pull request #5 from tripixdex/chore/pytest-pythonpath` (Command output: `git log -1 --oneline --decorate --date=iso`).
- File tree (depth 4, git-tracked) (Command output: `git ls-files | awk ... | sort -u`):
```
.github/workflows/python-ci.yml
.gitignore
.pre-commit-config.yaml
AGENTS.md
app.py
c_runtime/demo_c_sqlite
c_runtime/main.c
Changelog.md
CONTRIBUTING.md
create_db.py
data/raw/customer.csv
data/raw/deliveries.csv
data/raw/employees.csv
data/raw/orders.csv
data/raw/product.csv
data/raw/warehouses.csv
docs/DEMO.md
docs/TASKS.md
docs/WEB_DEMO.md
IRDBA.png
LICENSE
Makefile
notes_vlad
pyproject.toml
README.md
requirements.txt
scripts/demo.sh
scripts/qa.sh
src/__init__.py
src/cli/__init__.py
src/cli/actions.py
src/cli/data_quality.py
src/cli/menu.py
src/cli/prompts.py
src/cli/relationships.py
src/cli/sql_runner.py
src/db/__init__.py
src/db/builder.py
src/db/connection.py
src/db/ddl.py
src/db/loader.py
src/db/query.py
src/main.py
src/optimization/__init__.py
src/optimization/indexing.py
src/profiling/__init__.py
src/profiling/csv_profiler.py
src/profiling/stats.py
src/quality/__init__.py
src/quality/checks.py
src/runtime/app_service.py
src/runtime/demo_runner.py
src/runtime/sqlite_runner.py
src/schema/__init__.py
src/schema/ddl_generator.py
src/schema/designer.py
src/schema/fk_calibration.py
src/schema/fk_filter.py
src/schema/fk_graph.py
src/schema/inspector.py
src/schema/matcher.py
src/sql/ddl_generator.py
src/utils/__init__.py
src/utils/filesystem.py
src/utils/formatting.py
src/utils/health_report.py
src/utils/paths.py
tests/conftest.py
tests/contracts/test_ddl_contract.py
tests/contracts/test_fk_contract.py
tests/contracts/test_fk_filter_contract.py
tests/contracts/test_fk_inference_contract.py
tests/contracts/test_pk_contract.py
tests/contracts/test_profile_contract.py
tests/fixtures/customer.csv
tests/fixtures/deliveries.csv
tests/fixtures/employees.csv
tests/fixtures/orders.csv
tests/fixtures/product.csv
tests/fixtures/simple_customer.csv
tests/fixtures/simple_orders.csv
tests/fixtures/warehouses.csv
tests/integration/test_sqlite_execute.py
tests/unit/test_csv_profiler_robustness.py
tests/unit/test_csv_profiler.py
tests/unit/test_ddl_generator.py
tests/unit/test_fk_calibration.py
tests/unit/test_fk_graph.py
tests/unit/test_schema_designer.py
tests/unit/test_schema_overview.py
tests/validation/test_project_health.py
ui_app.py
ui/__init__.py
ui/app.py
ui/style.css
webui/app.py
```

# Xcode metadata (iOS)
- Xcode version: 16.4 (Command output: `xcodebuild -version` -> `Xcode 16.4` / `Build version 16F6`).
- Xcode developer dir: `/Applications/Xcode.app/Contents/Developer` (Command output: `xcode-select -p`).
- Schemes/targets: UNKNOWN (no `.xcodeproj` or `.xcworkspace` detected) (Command output: `rg --files -g '*.xcodeproj'` -> no output).
- Deployment target(s), device family, bundle IDs: UNKNOWN (no `.pbxproj` found because no Xcode project files exist) (Command output: `rg --files -g '*.xcodeproj'` -> no output). To prove: add/open an Xcode project and inspect its `.pbxproj`.
- Config keys (Info.plist/AppStorage/UserDefaults): UNKNOWN; no matches detected in repo (Command output: `rg -n "Info.plist|AppStorage|UserDefaults|NSUserDefaults"` -> no output). To prove: add iOS project or document config keys.
- Simulator availability: ENVIRONMENT_BLOCKER; `simctl` could not connect to CoreSimulatorService (Command output: `xcrun simctl list devices available` -> CoreSimulatorService connection invalid + connection refused errors).

# How to run (macOS zsh)
## VERIFIED_RUN commands
- None (STATIC_ONLY mode; no executions permitted).

## DERIVED_UNVERIFIED commands
- Create venv + install deps (Evidence: `README.md:15-20`, `docs/INSTRUCTIONS.md:4-9`).
  - `python -m venv .venv`
  - `source .venv/bin/activate`
  - `pip install -r requirements.txt`
- Run CLI menu: `make run` (Evidence: `README.md:21-24`, `docs/INSTRUCTIONS.md:11-14`, `Makefile:9-10`).
- Run tests: `make test` (Evidence: `README.md:37-40`, `Makefile:6-7`).
- Run demo script: `bash scripts/demo.sh` (Evidence: `README.md:31-35`).
- Run web UI: `bash scripts/run_web.sh` (Evidence: `docs/INSTRUCTIONS.md:16-22`) or `bash scripts/web_demo.sh` (Evidence: `README.md:55-56`).
- Web verification: `bash scripts/web_verify.sh` (Evidence: `docs/INSTRUCTIONS.md:52-54`).
- Build DB via script: `python scripts/build_db.py` (Evidence: `README.md:58-60`, `docs/INSTRUCTIONS.md:63-68`).
- C runtime: `make c-run` (Evidence: `README.md:42-47`, `docs/INSTRUCTIONS.md:70-74`, `Makefile:15-17`).

## Verification checklist
- CLI workflow: select CSV folder, analyze, build, SQL console (Evidence: `README.md:25-29`, `src/cli/menu.py:233-243`).
- Web UI workflow: upload, build, schema explorer, SQL console (Evidence: `docs/INSTRUCTIONS.md:24-50`, `webui/app.py:185-214`).
- SQL sanity checks in Web UI (Evidence: `docs/INSTRUCTIONS.md:76-118`).

# Architecture (foundation -> roof)
- Foundation: CSV parsing + delimiter detection + row normalization and SQLite execution (Evidence: `src/runtime/sqlite_runner.py:1-66`).
- Profiling: CSV profiling + type inference + statistics for PK candidates (Evidence: `src/profiling/csv_profiler.py:1-107`, `src/profiling/stats.py:4-39`).
- Schema design/inference: build table schemas and FK candidates (Evidence: `src/schema/designer.py:58-83`, `src/schema/matcher.py:47-160`).
- DDL generation: build SQLite CREATE TABLE statements with PK/FK constraints (Evidence: `src/schema/ddl_generator.py:27-90`).
- Runtime pipeline: analyze CSVs -> DDL -> create DB -> load CSVs -> schema overview (Evidence: `src/runtime/app_service.py:18-54`, `src/runtime/demo_runner.py:43-163`).
- CLI presentation: menu-driven flow, schema view, data quality, SQL runner, and export docs (Evidence: `src/cli/menu.py:85-257`, `src/cli/actions.py:11-28`, `src/cli/data_quality.py:60-97`, `src/cli/sql_runner.py:11-53`).
- Web UI presentation: upload/build/schema/SQL tabs and downloads (Evidence: `webui/app.py:85-217`).
- C runtime: CSV-to-SQLite loader + sample query (Evidence: `c_runtime/main.c:200-377`, `Makefile:15-17`).

# Dependencies
- Toolchain (stdlib): uses Python stdlib modules like `csv`, `sqlite3`, `pathlib` (Evidence: `src/profiling/csv_profiler.py:1-3`, `src/runtime/sqlite_runner.py:1-5`, `src/runtime/app_service.py:1-2`).
- Third-party (declared in requirements.txt): click, pytest, sqlalchemy, pandas, rich, pytest-cov, streamlit, textual (Evidence: `requirements.txt:1-8`).
- Dependency gaps: UNKNOWN. To prove: run a full import-to-requirements audit (e.g., `pip-audit` or static dependency check) and compare to `requirements.txt`.

# Features status matrix
- CSV profiling + type inference: IMPLEMENTED_UNVERIFIED (Evidence: `src/profiling/csv_profiler.py:28-107`).
- PK detection + schema design: IMPLEMENTED_UNVERIFIED (Evidence: `src/profiling/stats.py:4-39`, `src/schema/designer.py:58-83`).
- FK candidate inference: IMPLEMENTED_UNVERIFIED (Evidence: `src/schema/matcher.py:47-160`).
- DDL generation with PK/FK: IMPLEMENTED_UNVERIFIED (Evidence: `src/schema/ddl_generator.py:27-90`).
- SQLite build + CSV load pipeline: IMPLEMENTED_UNVERIFIED (Evidence: `src/runtime/demo_runner.py:43-73`, `src/runtime/sqlite_runner.py:16-60`).
- Terminal CLI workflow incl. schema overview + DDL display: IMPLEMENTED_UNVERIFIED (Evidence: `src/cli/menu.py:85-257`, `src/runtime/demo_runner.py:114-162`, `src/cli/actions.py:11-28`).
- Data quality report (nulls/PK dups/outliers): IMPLEMENTED_UNVERIFIED (Evidence: `src/cli/data_quality.py:11-97`).
- SQL console (CLI): IMPLEMENTED_UNVERIFIED (Evidence: `src/cli/sql_runner.py:11-53`).
- Web UI (upload/build/schema/SQL/downloads): IMPLEMENTED_UNVERIFIED (Evidence: `webui/app.py:85-217`).
- C runtime CSV->SQLite + sample query: IMPLEMENTED_UNVERIFIED (Evidence: `c_runtime/main.c:200-377`, `Makefile:15-17`).

# Tests / QA / CI
- Unit/integration/contract tests exist with assertions (Evidence: `tests/unit/test_csv_profiler.py:5-14`, `tests/integration/test_sqlite_execute.py:5-42`, `tests/contracts/test_fk_contract.py:9-55`).
- CI present via GitHub Actions running pytest + demo script (Evidence: `.github/workflows/python-ci.yml:1-35`).

# Risks & security
- Secrets scan: no matches found for common patterns (Command output: `rg -n "api[_-]?key|secret|token|password|passwd|credential|AWS|AKIA|BEGIN PRIVATE" -S` -> no output). UNKNOWN if secrets exist in non-matching patterns; prove by running a broader secret scanner.
- Runtime artifact tracked: `database/irdba.sqlite` is committed in repo (Command output: `rg --files -g '*.sqlite'` -> `database/irdba.sqlite`).
- Dirty working tree may hide regressions or unreviewed changes (Command output: `git status -sb` -> multiple `M/D/??` entries).
- CLI SQL runner has no explicit history handling (only direct input loop), so REPL history is likely absent (Evidence: `src/cli/sql_runner.py:11-53`).

# Next steps plan (2 hours / 1 day / 3 days)
- 2 hours: run `make test` and `make run`, capture output, and update REPORT with VERIFIED_RUN evidence.
- 1 day: clean runtime artifacts from git, document DB generation and expected outputs, and ensure CI uses a clean data directory.
- 3 days: add SQL history support (readline/history) and an optional ASCII ER view, plus coverage for web UI flows.

# Portfolio pitch
- "IRDBA builds SQLite databases from CSVs with inferred schema and FK candidates, offering both CLI and Streamlit UIs, plus a C runtime demo" (Evidence: `README.md:3-12`, `src/cli/menu.py:107-157`, `webui/app.py:85-217`, `c_runtime/main.c:200-377`).

# Evidence log
- `pwd` -> `/Users/vladgurov/desktop/study/data_base/irdba`.
- `git status -sb` -> `## fix/sqlite-ddl-fks` plus multiple `M/D/??` entries.
- `git log -1 --oneline --decorate --date=iso` -> `a4e6a334 (HEAD -> fix/sqlite-ddl-fks, origin/main, origin/HEAD, main, ...) Merge pull request #5 from tripixdex/chore/pytest-pythonpath`.
- `git ls-files | awk -F/ ... | sort -u` -> file tree list shown in Repo snapshot.
- `xcodebuild -version` -> `Xcode 16.4` / `Build version 16F6`.
- `xcode-select -p` -> `/Applications/Xcode.app/Contents/Developer`.
- `xcrun simctl list devices available` -> CoreSimulatorService connection invalid / connection refused errors.
- `rg --files -g '*.xcodeproj'` -> no output.
- `rg -n "Info.plist|AppStorage|UserDefaults|NSUserDefaults"` -> no output.
- `rg -n "api[_-]?key|secret|token|password|passwd|credential|AWS|AKIA|BEGIN PRIVATE" -S` -> no output.
- `rg --files -g '*.sqlite'` -> `database/irdba.sqlite`.
