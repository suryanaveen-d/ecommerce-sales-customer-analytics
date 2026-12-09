"""Export conformed Power BI tables and validate CSV round trips."""
import pandas as pd


def export_bi(path, orders, items, payments, rfm, start, end):
    products = items[["product_id", "category"]].drop_duplicates()
    dates = pd.DataFrame({"purchase_date": pd.date_range(orders.purchase_date.min().replace(month=1, day=1),
                    orders.purchase_date.max().replace(month=12, day=31))})
    dates["year"] = dates.purchase_date.dt.year
    dates["month"] = dates.purchase_date.dt.strftime("%Y-%m")
    dates["complete_month"] = dates.purchase_date.ge(start) & dates.purchase_date.lt(end)
    tables = {
        "Date": dates,
        "Orders": orders[["order_id", "customer_unique_id", "purchase_date", "customer_city",
                           "customer_state", "units", "revenue_cents", "freight_cents"]],
        "Items": items[["order_id", "order_item_id", "product_id", "price_cents", "freight_cents", "seller_id"]],
        "Payments": payments[["order_id", "payment_sequential", "payment_type", "payment_installments", "payment_cents"]],
        "Products": products,
        "Customers": rfm,
    }
    path.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        dest = path / f"{name}.csv"
        frame.to_csv(dest, index=False, date_format="%Y-%m-%d")
        expected = frame.copy()
        for column in expected.select_dtypes(include="datetime"):
            expected[column] = expected[column].dt.strftime("%Y-%m-%d")
        loaded = pd.read_csv(dest, keep_default_na=False,
                             dtype={c: str for c in expected if pd.api.types.is_string_dtype(expected[c])})
        pd.testing.assert_frame_equal(loaded, expected.reset_index(drop=True), check_dtype=False)
    for parent, child, key in [
        ("Date", "Orders", "purchase_date"), ("Customers", "Orders", "customer_unique_id"),
        ("Orders", "Items", "order_id"), ("Orders", "Payments", "order_id"),
        ("Products", "Items", "product_id"),
    ]:
        if not tables[parent][key].is_unique or not tables[child][key].isin(tables[parent][key]).all():
            raise ValueError(f"Invalid BI relationship {parent} -> {child}")
    return {name: len(frame) for name, frame in tables.items()}
