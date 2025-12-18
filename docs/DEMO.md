# IRDBA live demo (3–5 minutes)

Use this script to showcase the end-to-end flow: build a SQLite database from CSV files, inspect the generated schema, and run a few sample queries.

## Prep (30–60s)
1. Ensure dependencies are installed (see `README.md` for the quick `pip install -r requirements.txt`).
2. From the repo root, run tests if needed: `make test`.
3. Verify the raw CSVs are present at `data/raw` (they are committed to the repo).

## Run the demo (1–2m)
1. Execute the scripted flow:
   ```bash
   bash scripts/demo.sh
   ```
2. Point out what happens:
   - CSVs in `data/raw` are profiled and converted into a fresh SQLite DB at `database/demo.sqlite`.
   - The generated DDL is saved to `database/demo_schema.sql` (tracked `database/schema.sql` stays untouched).
   - A schema overview prints tables, columns, PK markers, inferred relationships (not enforced), and row counts.
   - Three curated SQL queries run and display formatted results.

If any step fails, the script exits with a non-zero status so you immediately know something went wrong.

## Live narration (1–2m)
1. Highlight the schema section: table list, PK markers, FK arrows, and row counts.
2. Walk through the three sample queries:
   - Top customers by revenue (join of `customer` + `orders`).
   - Delivery status distribution (`deliveries` aggregate).
   - Recent daily revenue with delivery counts (join `orders` + `deliveries`).
3. Call out that foreign key constraints are not enforced yet; the demo prints inferred relationship hints only.
4. (Optional) Open the DB in a local SQLite client or run an ad-hoc query using `python -m src.cli.sql_runner` style tools if you want to improvise.

## Reset and rerun (≤30s)
The script recreates the DB each time, so simply re-run `bash scripts/demo.sh` for a fresh start.
