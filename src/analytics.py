"""Pandas metrics at order, item, payment, customer and cohort grains."""
import numpy as np
import pandas as pd

# Recency from analysis snapshot, frequency across the observed window, BRL cents.
R_LIMITS = [30, 90, 180, 365]
M_LIMITS = [5_000, 10_000, 20_000, 50_000]


def facts(tables):
    orders = tables["orders"].merge(tables["customers"], on="customer_id", validate="many_to_one")
    items = tables["items"].merge(tables["products"][["product_id", "product_category_name"]],
                                  on="product_id", validate="many_to_one")
    translation = tables["translation"].set_index("product_category_name")["product_category_name_english"]
    items["category"] = (items.product_category_name.map(translation)
                         .fillna(items.product_category_name).fillna("Unknown"))
    totals = items.groupby("order_id").agg(revenue_cents=("price_cents", "sum"),
                                          freight_cents=("freight_cents", "sum"),
                                          units=("order_item_id", "size"))
    orders = orders.join(totals, on="order_id")
    orders[totals.columns] = orders[totals.columns].fillna(0).astype("int64")
    orders["purchase_date"] = orders.order_purchase_timestamp.dt.normalize()
    # Use only fully observed calendar months for growth and customer cohorts.
    latest = orders.purchase_date.max()
    first = orders.purchase_date.min().to_period("M").end_time.normalize() + pd.Timedelta(days=1)
    base = orders.loc[orders.order_status.eq("delivered") & orders.units.gt(0)].copy()
    # Stop after the last month with delivered activity, or before the final raw month.
    last_delivered = base.purchase_date.max().to_period("M")
    end = min(latest.to_period("M").start_time, (last_delivered + 1).start_time)
    base["month"] = base.purchase_date.dt.strftime("%Y-%m")
    base["year"] = base.purchase_date.dt.year
    eligible_items = items.merge(base[["order_id"]], on="order_id", validate="many_to_one")
    payments = tables["payments"].merge(base[["order_id"]], on="order_id", validate="many_to_one")
    return base, eligible_items, payments, first, end


def customer_metrics(orders, snapshot):
    customers = orders.groupby("customer_unique_id").agg(
        first_purchase=("purchase_date", "min"), last_purchase=("purchase_date", "max"),
        frequency=("order_id", "nunique"), monetary_cents=("revenue_cents", "sum")).reset_index()
    customers["recency"] = (snapshot - customers.last_purchase).dt.days
    r, f, m = customers.recency, customers.frequency, customers.monetary_cents
    customers["r_score"] = 5 - np.searchsorted(R_LIMITS, r, side="left")
    customers["f_score"] = f.clip(upper=5)
    customers["m_score"] = 1 + np.searchsorted(M_LIMITS, m, side="left")
    customers["segment"] = np.select(
        [r.le(90) & f.ge(3) & m.gt(20_000), r.le(180) & f.ge(2),
         r.le(30) & f.eq(1), r.le(90), r.le(365) & (f.ge(2) | m.gt(20_000)),
         r.le(365)],
        ["Champions", "Loyal Customers", "New Customers", "Potential Loyalists",
         "At Risk", "Hibernating"], default="Lost Customers")
    return customers


def retention(orders, start, end):
    observed = orders.loc[orders.purchase_date.lt(end), ["customer_unique_id", "purchase_date"]].copy()
    observed["activity"] = observed.purchase_date.dt.to_period("M")
    observed["cohort"] = observed.groupby("customer_unique_id").activity.transform("min")
    observed = observed.loc[observed.cohort.ge(start.to_period("M"))]
    age = observed.activity.astype("int64") - observed.cohort.astype("int64")
    counts = observed.groupby(["cohort", age.rename("age")]).customer_unique_id.nunique().unstack()
    if counts.empty:
        return counts, counts.copy()
    last_month = end.to_period("M").ordinal - 1
    counts = counts.reindex(columns=range(last_month - counts.index.min().ordinal + 1))
    for cohort in counts.index:
        elapsed = last_month - cohort.ordinal
        counts.loc[cohort, :elapsed] = counts.loc[cohort, :elapsed].fillna(0)
    return counts, counts.div(counts[0], axis=0)


def summaries(orders, items, payments, rfm, start, end):
    def sales(dimensions):
        return orders.groupby(dimensions).agg(revenue_cents=("revenue_cents", "sum"),
            orders=("order_id", "size"), customers=("customer_unique_id", "nunique"),
            units=("units", "sum")).reset_index()
    def products(dimension):
        return items.groupby(dimension).agg(revenue_cents=("price_cents", "sum"),
                                           units=("order_item_id", "size")).reset_index()
    monthly = sales("month")
    last_complete = end.to_period("M") - 1
    last_shown = max(pd.Period(monthly.month.max(), freq="M"), last_complete)
    month_index = pd.period_range(monthly.month.min(), last_shown, freq="M").astype(str)
    monthly = monthly.set_index("month").reindex(month_index, fill_value=0).rename_axis("month").reset_index()
    dates = pd.to_datetime(monthly.month)
    complete = dates.ge(start) & dates.lt(end)
    previous = monthly.revenue_cents.shift()
    monthly["mom_growth"] = (monthly.revenue_cents.div(previous) - 1).where(
        complete & complete.shift(fill_value=False) & previous.gt(0))
    category = products("category")
    category["share"] = category.revenue_cents / category.revenue_cents.sum()
    state = sales("customer_state")
    state["share"] = state.revenue_cents / state.revenue_cents.sum()
    payment = payments.groupby("payment_type").agg(payment_cents=("payment_cents", "sum"),
                    records=("payment_cents", "size"), orders=("order_id", "nunique")).reset_index()
    return {"daily": sales("purchase_date"), "monthly": monthly, "yearly": sales("year"),
            "products": products(["product_id", "category"]), "categories": category,
            "states": state, "cities": sales(["customer_state", "customer_city"]),
            "payments": payment, "installments": payments.groupby(
                ["payment_type", "payment_installments"])["payment_cents"].agg(["size", "sum"]).reset_index(),
            "frequency": rfm.groupby("frequency")["monetary_cents"].agg(["size", "mean"]).reset_index(),
            "segments": rfm.groupby("segment")["monetary_cents"].agg(["size", "sum"]).reset_index(),
            "customer_type": rfm.assign(customer_type=np.where(rfm.frequency.gt(1), "Repeat", "One-time"))
                .groupby("customer_type").monetary_cents.agg(["size", "mean", "sum"]).reset_index()}
