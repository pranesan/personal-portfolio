# Task Activity Analytics — synthetic ETL demonstration

A small, reproducible personal practice project prepared for this portfolio with AI assistance. Inspired by the confirmed experience of collecting task activity, usage and workload statistics, but **not a copy of the employer's Task Management Portal**. All event IDs, dates, durations and users in this repository are invented solely for demonstration. No company records, source code or metrics are used.

## Workflow
1. **Extract:** read a synthetic activity CSV.
2. **Transform:** clean whitespace, validate required fields, dates, statuses and nonnegative durations, deduplicate event IDs, quarantine rejected records.
3. **Load:** rebuild a SQLite table deterministically and use parameterized inserts.
4. **Aggregate:** SQL user-level task/workload metrics and daily active-user counts; export reports as CSV.

### Run locally (Python 3.10+; no packages)
```sh
python pipeline.py --self-test
python pipeline.py --input sample.csv --output output
```

Files: `activity.sqlite`, `user_workload.csv`, `daily_activity.csv`, `rejected.csv`.

The sample contains 11 records; after validation and deduplication, the expected result is 8 accepted and 3 rejected. The expected workload by synthetic user is 65, 75, and 52 minutes.

The [browser demo](https://pranesan.github.io/personal-portfolio/projects/task-activity-etl/) shows the same fixed sample calculations without installing Python. The Python self-test is included for local verification.

**Scope:** a learning/demo pipeline, not a production Databricks or Airflow deployment.