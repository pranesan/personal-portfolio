"""Synthetic task activity ETL practice project. No company data or code."""
import argparse
import csv
import sqlite3
from datetime import date
from pathlib import Path

FIELDS = ("event_id", "user_id", "task_id", "event_date", "status", "duration_minutes")
STATUSES = {"assigned", "in_progress", "completed"}
SCHEMA = """
CREATE TABLE events (
  event_id TEXT PRIMARY KEY, user_id TEXT NOT NULL, task_id TEXT NOT NULL,
  event_date TEXT NOT NULL, status TEXT NOT NULL
  CHECK(status IN ('assigned','in_progress','completed')),
  duration_minutes INTEGER NOT NULL CHECK(duration_minutes >= 0)
)
"""
REPORT_SQL = """
SELECT user_id, COUNT(*) AS events, COUNT(DISTINCT task_id) AS distinct_tasks,
       COUNT(DISTINCT CASE WHEN status='completed' THEN task_id END) AS completed_tasks,
       SUM(duration_minutes) AS workload_minutes
FROM events GROUP BY user_id ORDER BY user_id
"""
DAILY_SQL = """
SELECT event_date, COUNT(*) AS events, COUNT(DISTINCT user_id) AS active_users,
       COUNT(DISTINCT task_id) AS distinct_tasks,
       SUM(duration_minutes) AS workload_minutes
FROM events GROUP BY event_date ORDER BY event_date
"""

def clean(source):
    seen, rows, rejected = set(), [], []
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("CSV header must match sample.csv exactly")
        for line_no, raw in enumerate(reader, start=2):
            row = {field: (raw.get(field) or "").strip() for field in FIELDS}
            try:
                if None in raw or not all(row.values()):
                    raise ValueError("missing or extra field")
                if row["event_id"] in seen:
                    raise ValueError("duplicate event ID")
                parsed_date = date.fromisoformat(row["event_date"])
                if parsed_date.isoformat() != row["event_date"]:
                    raise ValueError("date must be YYYY-MM-DD")
                if row["status"] not in STATUSES:
                    raise ValueError("unknown status")
                duration = int(row["duration_minutes"])
                if duration < 0:
                    raise ValueError("negative duration")
            except ValueError as exc:
                rejected.append((line_no, row["event_id"], str(exc)))
                continue
            seen.add(row["event_id"])
            rows.append((row["event_id"], row["user_id"], row["task_id"],
                         row["event_date"], row["status"], duration))
    return rows, rejected

def write_report(path, headers, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)

def run(source, output):
    rows, rejected = clean(source)
    output.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(output / "activity.sqlite") as connection:
        connection.execute("DROP TABLE IF EXISTS events")
        connection.execute(SCHEMA)
        connection.executemany("INSERT INTO events VALUES (?,?,?,?,?,?)", rows)
        for filename, query in (("user_workload.csv", REPORT_SQL),
                                ("daily_activity.csv", DAILY_SQL)):
            cursor = connection.execute(query)
            write_report(output / filename, [item[0] for item in cursor.description],
                         cursor.fetchall())
    write_report(output / "rejected.csv", ("line", "event_id", "reason"), rejected)
    return len(rows), len(rejected)

def self_test():
    import tempfile
    source = Path(__file__).with_name("sample.csv")
    with tempfile.TemporaryDirectory() as temp:
        output = Path(temp)
        assert run(source, output) == (8, 3)
        assert run(source, output) == (8, 3)
        with sqlite3.connect(output / "activity.sqlite") as connection:
            assert connection.execute("SELECT COUNT(*) FROM events").fetchone() == (8,)
            assert connection.execute(REPORT_SQL).fetchall() == [
                ("U01", 3, 2, 1, 65), ("U02", 3, 1, 1, 75), ("U03", 2, 2, 1, 52)
            ]
        print("Synthetic pipeline self-test passed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("sample.csv"))
    parser.add_argument("--output", type=Path, default=Path("output"))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        valid, rejected = run(args.input, args.output)
        print(f"Loaded {valid} unique events; rejected {rejected} records.")
