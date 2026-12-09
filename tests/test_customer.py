import pandas as pd

from src.analytics import customer_metrics, retention


def test_rfm_thresholds_and_customer_key():
    snapshot = pd.Timestamp("2018-07-01")
    orders = pd.DataFrame({"customer_unique_id": ["c", "c", "c", "n", "l", "s"],
        "purchase_date": snapshot - pd.to_timedelta([91, 92, 90, 30, 366, 31], unit="D"),
        "order_id": list("abcdef"), "revenue_cents": [5000, 5000, 10001, 5000, 1000, 10000]})
    customers = customer_metrics(orders, snapshot).set_index("customer_unique_id")
    assert customers.loc["c", ["segment", "frequency", "r_score", "m_score"]].tolist() == [
        "Champions", 3, 4, 4]
    assert customers.loc["n", ["segment", "m_score"]].tolist() == ["New Customers", 1]
    assert customers.loc["l", "segment"] == "Lost Customers"
    assert customers.loc["s", "segment"] == "Potential Loyalists"


def test_retention_uses_distinct_customers_and_masks_future():
    orders = pd.DataFrame({"customer_unique_id": ["a", "b", "a", "a", "c", "c"],
        "purchase_date": pd.to_datetime(["2018-01-05", "2018-01-20", "2018-02-01", "2018-02-09",
                                         "2018-02-15", "2018-04-01"])})
    counts, rates = retention(orders, pd.Timestamp("2018-01-01"), pd.Timestamp("2018-04-01"))
    assert rates.loc[pd.Period("2018-01"), 1] == .5
    assert counts.loc[pd.Period("2018-01"), 2] == 0
    assert pd.isna(rates.loc[pd.Period("2018-02"), 2])
