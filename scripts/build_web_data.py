"""Package allowlisted aggregate reports for the static website."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
DESTINATION = ROOT / "website/data/analytics.json"


def read(folder, name):
    with (OUTPUTS / folder / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def columns(rows, text_fields, integer_fields):
    return [{field: row[field] for field in text_fields}
            | {field: int(row[field]) for field in integer_fields} for row in rows]


def main():
    report = json.loads((OUTPUTS / "reports/metrics.json").read_text(encoding="utf-8"))
    metrics = {key: report[key] for key in (
        "sales_start", "sales_end", "rfm_snapshot", "orders_all_statuses",
        "eligible_orders", "item_lines", "customers", "repeat_customers",
        "one_time_customers", "repeat_rate", "revenue_cents", "freight_cents",
        "payment_cents", "average_order_brl", "average_customer_spend_brl",
    )}
    monthly = columns(read("analysis", "monthly"), ["month"], ["revenue_cents", "orders", "units"])
    statuses = columns(read("sql", "order_status"), ["order_status"], ["orders"])
    payments = columns(read("analysis", "payments"), ["payment_type"], ["payment_cents", "records", "orders"])
    categories = columns(read("analysis", "categories"), ["category"], ["revenue_cents", "units"])
    states = columns(read("analysis", "states"), ["customer_state"],
                     ["revenue_cents", "orders", "customers", "units"])

    daily = []
    for row in read("analysis", "daily"):
        orders = int(row["orders"])
        daily.append({"date": row["purchase_date"], "revenue_cents": int(row["revenue_cents"]) if orders >= 5 else None})
    cities = columns((row for row in read("analysis", "cities") if int(row["orders"]) >= 5),
                     ["customer_state", "customer_city"], ["revenue_cents", "orders", "customers"])
    # Browser aliases allow product comparison without distributing source identifiers.
    products = sorted(read("analysis", "products"),
                      key=lambda row: (-int(row["revenue_cents"]), row["product_id"]))
    products = [{"label": f"Product {index:04d}", "category": row["category"],
                 "revenue_cents": int(row["revenue_cents"]), "units": int(row["units"])}
                for index, row in enumerate((row for row in products if int(row["units"]) >= 5), 1)]

    counts = {row["cohort"]: row for row in read("analysis", "cohort_counts")}
    exposure = sum(int(float(row["0"])) for row in counts.values() if row["1"])
    returns = sum(int(float(row["1"])) for row in counts.values() if row["1"])
    cohorts = [{"month": row["cohort"], "size": int(float(counts[row["cohort"]]["0"])),
                "rates": [float(row[str(age)]) if row[str(age)] else None for age in range(len(row) - 1)]}
               for row in read("analysis", "cohort_retention")
               if float(counts[row["cohort"]]["0"]) >= 5]

    for rows, column, key in (
        (monthly, "revenue_cents", "revenue_cents"), (monthly, "orders", "eligible_orders"),
        (statuses, "orders", "orders_all_statuses"), (payments, "payment_cents", "payment_cents"),
        (categories, "revenue_cents", "revenue_cents"), (states, "revenue_cents", "revenue_cents"),
    ):
        if sum(row[column] for row in rows) != metrics[key]:
            raise ValueError(f"Aggregate {column} failed reconciliation with {key}")
    buyer_types = [{"name": row["customer_type"], "buyers": int(row["size"]), "mean_cents": float(row["mean"])}
                   for row in read("analysis", "customer_type")]
    if sum(row["buyers"] for row in buyer_types) != metrics["customers"]:
        raise ValueError("Buyer counts failed reconciliation")
    snapshot = {
        "metrics": metrics, "monthly": monthly, "daily": daily, "statuses": statuses, "payments": payments,
        "categories": categories, "products": products, "states": states, "cities": cities,
        "activity": columns(read("sql", "monthly_activity"), ["month"],
                            ["active_buyers", "new_buyers", "returning_buyers"]),
        "frequency": columns(read("analysis", "frequency"), [], ["frequency", "size"]),
        "segments": columns(read("analysis", "segments"), ["segment"], ["size", "sum"]),
        "buyer_types": buyer_types, "cohorts": cohorts,
        "next_month": {"eligible_buyers": exposure, "returning_buyers": returns},
    }
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()
