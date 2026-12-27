#!/usr/bin/env python3
"""Retail sales ETL using only Python's standard library and synthetic data."""
import argparse, csv, sqlite3, re
from pathlib import Path
from datetime import date
from decimal import Decimal, InvalidOperation

ROOT = Path(__file__).resolve().parent
FIELDS = ("order_id", "order_date", "category", "quantity", "unit_price")
CATEGORIES = {"Electronics", "Books", "Home"}

def transform(rows):
    clean, rejected, seen = [], [], set()
    for i, record in enumerate(rows, 2):
        r = {k: (record.get(k) or "").strip() for k in FIELDS}
        try:
            if not re.fullmatch(r"O[0-9]+", r["order_id"]): raise ValueError("Invalid order ID")
            if r["order_id"] in seen: raise ValueError("Duplicate order ID")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["order_date"]): raise ValueError("Invalid date")
            date.fromisoformat(r["order_date"])
            if r["category"] not in CATEGORIES: raise ValueError("Unknown category")
            if not re.fullmatch(r"[1-9][0-9]*", r["quantity"]): raise ValueError("Invalid quantity")
            qty = int(r["quantity"])
            if qty > 100000: raise ValueError("Invalid quantity")
            if not re.fullmatch(r"\d+(?:\.\d{1,2})?", r["unit_price"]): raise ValueError("Invalid price")
            cents = int(Decimal(r["unit_price"]) * 100)
            if not 0 < cents <= 100000000: raise ValueError("Invalid price")
            clean.append((r["order_id"],r["order_date"],r["category"],qty,cents))
            seen.add(r["order_id"])
        except (ValueError, InvalidOperation, OverflowError) as e:
            rejected.append({"line": i, "order_id": r["order_id"], "reason": str(e)})
    return clean, rejected

def run(source, dest):
    dest.mkdir(parents=True, exist_ok=True)
    with source.open(newline="") as f:
        reader=csv.DictReader(f)
        if tuple(reader.fieldnames or ()) != FIELDS: raise ValueError("Unexpected CSV schema")
        clean, rejected=transform(reader)
    with sqlite3.connect(dest/"sales.sqlite") as db:
        db.executescript("DROP TABLE IF EXISTS sales; CREATE TABLE sales(order_id TEXT PRIMARY KEY, order_date TEXT NOT NULL, category TEXT NOT NULL, quantity INTEGER CHECK(quantity>0), unit_price_cents INTEGER CHECK(unit_price_cents>0));")
        db.executemany("INSERT INTO sales VALUES(?,?,?,?,?)",clean)
        report=db.execute("SELECT category, COUNT(*) AS orders, SUM(quantity) AS units, SUM(quantity*unit_price_cents) AS revenue_cents FROM sales GROUP BY category ORDER BY category").fetchall()
    with (dest/"rejected.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["line","order_id","reason"]);w.writeheader();w.writerows(rejected)
    with (dest/"category_report.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["category","orders","units","revenue_inr"]);w.writerows((a,b,c,f"{d/100:.2f}") for a,b,c,d in report)
    print(f"Accepted: {len(clean)} | Rejected: {len(rejected)} | Revenue: INR {sum(r[3] for r in report)/100:.2f}")
    return clean, rejected, report

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",type=Path,default=ROOT/"sales.csv");p.add_argument("--output",type=Path,default=ROOT/"output");a=p.parse_args();run(a.input,a.output)
