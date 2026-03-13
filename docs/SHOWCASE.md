# IRDBA showcase script (7–10 minutes)

Use this as your spoken script while running the demo commands below.

## 0) One‑liner context (15–20s)
“IRDBA takes raw CSVs without a predefined schema, infers tables/keys,
builds a SQLite database, and provides a Web UI for inspection.”

## 1) Live Web UI (5–7m)
Command:
```bash
bash scripts/run_web.sh
```
Steps:
1) Upload CSVs (or use defaults)
2) Build DB tab → build pipeline
3) Schema Explorer → tables + PK/FK
4) SQL Console → run a query

Suggested queries:
```sql
SELECT COUNT(*) AS orders_count FROM orders;
```
```sql
SELECT customer_id, SUM(total_price) AS total_spent
FROM orders
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 5;
```

## 4) What the system did (30–60s)
Say:
- “Profiling: delimiter detection, nulls/uniques, type inference.”
- “Schema: PK + FK candidates, calibrated FKs, DDL generated.”
- “Runtime: SQLite DB created, CSVs loaded, SQL is available.”

## 5) Where to look in code (quick pointers)
- CSV profiling: `src/profiling/csv_profiler.py`
- Schema inference: `src/schema/*`
- DB build: `src/runtime/demo_runner.py`
- Web UI: `webui/app.py`
