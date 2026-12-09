"""Cross-check independently aggregated SQL and Pandas outputs."""
import math

import pandas as pd


def reconcile(orders, items, rfm, summaries, queries):
    assert len(orders) == queries["total_orders"].orders.iloc[0]
    assert orders.revenue_cents.sum() == items.price_cents.sum() == queries["total_sales"].revenue_cents.iloc[0]
    assert math.isclose(orders.revenue_cents.mean(), queries["average_order_value"].iloc[0, 0])
    assert len(rfm) == queries["customer_spending"].customers.iloc[0]
    assert math.isclose(rfm.monetary_cents.mean(), queries["customer_spending"].average_spend_cents.iloc[0])
    assert int(rfm.frequency.gt(1).sum()) == queries["repeat_customers"].repeat_customers.iloc[0]
    assert math.isclose(rfm.frequency.gt(1).mean(), queries["repeat_customers"].repeat_rate.iloc[0])
    columns = list(queries["segmentation"])
    pd.testing.assert_frame_equal(rfm[columns].reset_index(drop=True), queries["segmentation"], check_dtype=False)
    keys = {"daily": ["purchase_date"], "yearly": ["year"], "states": ["customer_state"],
            "cities": ["customer_state", "customer_city"], "categories": ["category"],
            "payments": ["payment_type"]}
    query_names = {"daily": "daily_sales", "yearly": "yearly_sales", "payments": "payment_methods"}
    for name, index in keys.items():
        sql = queries[query_names.get(name, name)].sort_values(index).reset_index(drop=True)
        python = summaries[name][list(sql)].sort_values(index).reset_index(drop=True)
        if name == "daily":
            python["purchase_date"] = python.purchase_date.dt.strftime("%Y-%m-%d")
        if name == "yearly":
            python["year"] = python.year.astype(str)
        pd.testing.assert_frame_equal(python, sql, check_dtype=False)
    growth = queries["month_over_month"].set_index("month").growth
    pd.testing.assert_series_equal(summaries["monthly"].set_index("month").mom_growth.reindex(growth.index),
                                   growth, check_names=False, check_dtype=False)
