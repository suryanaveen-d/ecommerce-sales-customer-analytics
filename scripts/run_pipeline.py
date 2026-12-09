"""Build processed data, SQLite, reconciled analyses, BI exports and figures."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import pandas as pd

from src.analytics import customer_metrics, facts, retention, summaries
from src.config import ROOT
from src.data_cleaning import clean
from src.data_loader import load
from src.database import build, run_queries
from src.exports import export_bi
from src.validation import reconcile


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def run(raw, processed, output):
    raw_tables, manifest = load(raw)
    tables, quality = clean(raw_tables)
    processed.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(processed / f"{name}.csv.gz", index=False,
                     compression={"method": "gzip", "mtime": 0})
    build(processed / "olist.sqlite", tables)
    orders, items, payments, start, end = facts(tables)
    latest = tables["orders"].order_purchase_timestamp.max().normalize()
    snapshot = latest + pd.Timedelta(days=1)
    rfm = customer_metrics(orders, snapshot)
    counts, rates = retention(orders, start, end)
    summary = summaries(orders, items, payments, rfm, start, end)
    with closing(sqlite3.connect(processed / "olist.sqlite")) as db:
        queries = run_queries(db)
        checks = (ROOT / "sql/data_quality.sql").read_text().strip().rstrip(";").split(";")
        quality["sqlite"] = [pd.read_sql_query(sql, db).to_dict("records") for sql in checks]
    reconcile(orders, items, rfm, summary, queries)
    quality["outlier_review"] = {
        name: {col: {str(k): int(v) for k, v in frame[col].quantile([0, .5, .95, .99, 1]).items()}
               for col in columns}
        for name, frame, columns in [
            ("items", tables["items"], ["price_cents", "freight_cents"]),
            ("payments", tables["payments"], ["payment_cents", "payment_installments"]),
            ("eligible_orders", orders, ["revenue_cents", "units"]),
        ]
    }
    quality["outlier_review"]["max_item_price_context"] = (
        tables["items"].nlargest(3, "price_cents")[["price_cents", "freight_cents"]].to_dict("records"))
    quality["geo_coordinates_outside_brazil_bbox"] = int((
        ~tables["geolocation"].geolocation_lat.between(-34, 6) |
        ~tables["geolocation"].geolocation_lng.between(-74, -28)).sum())
    quality["source"] = manifest
    reports = output / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    write_json(reports / "data_quality.json", quality)
    for subdir, frames in [("sql", queries), ("analysis", summary | {
            "cohort_counts": counts, "cohort_retention": rates})]:
        target = output / subdir
        target.mkdir(parents=True, exist_ok=True)
        for name, frame in frames.items():
            frame.to_csv(target / f"{name}.csv", index=name.startswith("cohort_"))
    rows = export_bi(output / "exports", orders, items, payments, rfm, start, end)
    metrics = {
        "sales_start": str(orders.purchase_date.min().date()),
        "sales_end": str(orders.purchase_date.max().date()),
        "growth_start": str(start.date()), "growth_end_exclusive": str(end.date()),
        "rfm_snapshot": str(snapshot.date()), "orders_all_statuses": len(tables["orders"]),
        "eligible_orders": len(orders), "item_lines": len(items), "customers": len(rfm),
        "repeat_customers": int(rfm.frequency.gt(1).sum()),
        "one_time_customers": int(rfm.frequency.eq(1).sum()),
        "repeat_rate": float(rfm.frequency.gt(1).mean()),
        "revenue_cents": int(orders.revenue_cents.sum()),
        "freight_cents": int(orders.freight_cents.sum()),
        "payment_cents": int(payments.payment_cents.sum()),
        "average_order_brl": float(orders.revenue_cents.mean() / 100),
        "average_items_per_order": float(orders.units.mean()),
        "average_customer_spend_brl": float(rfm.monetary_cents.mean() / 100),
        "sql_queries_executed": len(queries), "bi_csv_rows": rows,
        "python_sql_reconciliation": "passed",
    }
    write_json(reports / "metrics.json", metrics)
    from src.visualizations import charts
    charts(output / "charts", summary, rfm, rates)
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--processed", type=Path, default=ROOT / "data/processed")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    run(args.raw, args.processed, args.output)
