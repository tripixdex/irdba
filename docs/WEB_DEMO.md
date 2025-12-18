# IRDBA web demo (3–5 minutes)

This Streamlit UI walks through the same pipeline as the CLI: upload CSVs, build a SQLite DB, inspect the schema, and run SQL.

## Quick start
```bash
make web
# then open http://localhost:8501
```

## Talk track
1) **Upload CSVs** — drop multiple CSVs. The page shows a preview (first 5 rows) and detected column types from the profiler.
2) **Build DB** — click **Build SQLite DB**. Narrate the log panel that shows each internal step and where artifacts land (`database/demo.sqlite`, `database/demo_schema.sql`).
3) **Schema Explorer** — highlight tables, PK markers, inferred FK hints, and row counts.
4) **SQL Console** — run a sample query (e.g., `SELECT * FROM customer LIMIT 5;`) and show result/error handling.
5) **Download artifacts** — point out the buttons to grab the database and schema files.

## Screenshot guidance
After starting `make web`, capture:
- Upload area with at least one CSV previewed.
- Build DB log panel showing completed steps.
- Schema Explorer table and SQL query result.
