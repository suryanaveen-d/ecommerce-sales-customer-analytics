from contextlib import closing
import json
import sqlite3

import pandas as pd
import pytest

from src.config import ROOT
from src.database import catalog


@pytest.fixture(scope="module")
def generated():
    database = ROOT / "data/processed/olist.sqlite"
    if not database.exists():
        pytest.skip("Run the Olist pipeline to execute artifact integration tests")
    return database, json.loads((ROOT / "outputs/reports/metrics.json").read_text())


def test_full_query_catalog_and_constraints(generated):
    database, metrics = generated
    with closing(sqlite3.connect(database)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        names = {name for name, _, sql in catalog() if db.execute(sql).description}
        assert len(names) == metrics["sql_queries_executed"] >= 25


def test_money_and_order_grains(generated):
    database, metrics = generated
    with closing(sqlite3.connect(database)) as db:
        assert db.execute("SELECT SUM(price_cents) FROM sales_items").fetchone()[0] == metrics["revenue_cents"]
        assert db.execute("SELECT SUM(payment_cents) FROM sales_payments").fetchone()[0] == metrics["payment_cents"]
        value, orders, identities, lines = db.execute("""
          SELECT SUM(revenue_cents), COUNT(DISTINCT order_id), COUNT(DISTINCT customer_unique_id), SUM(units)
          FROM sales_orders""").fetchone()
        assert (value, orders, identities, lines) == (
            metrics["revenue_cents"], metrics["eligible_orders"], metrics["customers"], metrics["item_lines"])
        assert value / 100 / orders == pytest.approx(metrics["average_order_brl"])


def test_exports_and_customer_reconciliation(generated):
    _, metrics = generated
    exports = ROOT / "outputs/exports"
    for name, count in metrics["bi_csv_rows"].items():
        assert len(pd.read_csv(exports / f"{name}.csv")) == count
    rfm = pd.read_csv(exports / "Customers.csv")
    assert rfm.customer_unique_id.is_unique
    assert rfm.monetary_cents.sum() == metrics["revenue_cents"]
    assert rfm.frequency.sum() == metrics["eligible_orders"]
    assert rfm.frequency.gt(1).mean() == pytest.approx(metrics["repeat_rate"])
    assert len(list((ROOT / "outputs/charts").glob("*.png"))) == 10


def test_retention_against_sqlite(generated):
    database, metrics = generated
    start, end = metrics["growth_start"], metrics["growth_end_exclusive"]
    with closing(sqlite3.connect(database)) as db:
        expected = db.execute("""
          SELECT SUBSTR(h.first_purchase, 1, 7) AS cohort, s.month,
                 COUNT(DISTINCT s.customer_unique_id)
          FROM sales_orders s JOIN historical_customers h USING (customer_unique_id)
          WHERE h.first_purchase >= ? AND s.purchase_date < ?
          GROUP BY cohort, s.month
        """, (start, end)).fetchall()
    counts = pd.read_csv(ROOT / "outputs/analysis/cohort_counts.csv", index_col="cohort")
    rates = pd.read_csv(ROOT / "outputs/analysis/cohort_retention.csv", index_col="cohort")
    expected_by_month = {(cohort, month): buyers for cohort, month, buyers in expected}
    assert set(counts.index) == {cohort for cohort, _, _ in expected}
    for cohort, row in counts.iterrows():
        for age, buyers in row.items():
            month = str(pd.Period(cohort, freq="M") + int(age))
            rate = rates.loc[cohort, age]
            if month < end[:7]:
                assert buyers == expected_by_month.get((cohort, month), 0)
                assert rate == pytest.approx(buyers / row["0"])
            else:
                assert pd.isna(buyers) and pd.isna(rate)
