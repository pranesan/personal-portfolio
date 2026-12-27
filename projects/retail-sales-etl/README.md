# Retail Sales ETL Pipeline
A beginner-friendly, AI-assisted portfolio learning project using synthetic retail orders only. Not employer data or professional experience.

## Workflow
CSV extract → validate fields and reject invalid records → deduplicate valid order IDs → load a SQLite table → aggregate revenue and units with SQL → export quality log and category report.

## Run
Requires Python 3.10+ (standard library only).
```bash
python pipeline.py
python -m unittest -v test_pipeline.py
```
Outputs: `output/sales.sqlite`, `output/category_report.csv`, `output/rejected.csv`. Re-running replaces the target table and report, rather than appending duplicate rows. Prices use integer paise to avoid floating-point rounding. First valid row for an ID wins.

The supplied data contains 12 rows: 8 valid and 4 rejected (duplicate order, negative quantity, invalid date, missing price); total revenue ₹9,500. Use `queries.sql` for category, daily and uniqueness checks.

[Interactive browser demonstration](https://pranesan.github.io/personal-portfolio/projects/retail-sales-etl/). The demo runs equivalent validation and aggregation in JavaScript locally; it does not run a remote Python/SQLite server.
