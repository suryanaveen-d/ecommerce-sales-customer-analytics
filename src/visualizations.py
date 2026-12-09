"""Generate print-ready descriptive charts with consistent formatting."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import pandas as pd
import seaborn as sns

BLUE = "#176786"
GOLD = "#D48123"


def charts(path, summary, rfm, rates):
    path.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({"axes.titleweight": "bold", "axes.titlepad": 14,
                         "axes.labelcolor": "#26354A", "text.color": "#18283C"})

    def save(fig, name):
        fig.savefig(path / f"{name}.png", dpi=220, bbox_inches="tight", facecolor="white")
        plt.close(fig)

    for name, field, title in [("monthly", "month", "Monthly merchandise revenue"),
                                ("daily", "purchase_date", "Daily merchandise revenue")]:
        frame = summary[name]
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(pd.to_datetime(frame[field]), frame.revenue_cents / 100, color=BLUE,
                linewidth=2 if name == "monthly" else 1)
        ax.set(title=title, xlabel="Purchase date", ylabel="Merchandise revenue (BRL)")
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        fig.autofmt_xdate()
        save(fig, name)

    specs = [
        ("categories", "category", "revenue_cents", "Leading product categories", "Merchandise revenue (BRL)", 10, 100),
        ("products", "product_id", "units", "Top products by units", "Item lines", 10, 1),
        ("states", "customer_state", "revenue_cents", "Leading states by merchandise sales", "Merchandise revenue (BRL)", 10, 100),
        ("payments", "payment_type", "payment_cents", "Recorded payments by method", "Payment value (BRL)", 10, 100),
        ("segments", "segment", "size", "Customers by RFM segment", "Customers", 10, 1),
        ("customer_type", "customer_type", "mean", "Historical spend by purchase frequency", "Average historical spend (BRL)", 2, 100),
    ]
    for name, label, value, title, unit, limit, divisor in specs:
        frame = summary[name].nlargest(limit, value).copy()
        fig, ax = plt.subplots(figsize=(9, 4.8))
        ax.barh(frame[label].astype(str).str.replace("_", " "), frame[value] / divisor, color=BLUE)
        ax.invert_yaxis()
        ax.set(title=title, xlabel=unit)
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        save(fig, name)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, score, label in zip(axes, ["r_score", "f_score", "m_score"],
                                ["Recency", "Frequency", "Monetary"], strict=True):
        counts = rfm[score].value_counts().reindex(range(1, 6), fill_value=0)
        ax.bar(counts.index, counts, color=GOLD)
        ax.set(xlabel=f"{label} score", xticks=range(1, 6))
    axes[0].set_ylabel("Customers")
    fig.suptitle("Distribution of RFM scores", fontweight="bold")
    fig.tight_layout()
    save(fig, "rfm")

    if not rates.empty:
        fig, ax = plt.subplots(figsize=(12, 7))
        shown = rates.iloc[:, :13] * 100
        sns.heatmap(shown, ax=ax, cmap="YlGnBu", vmin=0, vmax=max(3, shown.iloc[:, 1:].max().max()),
                    annot=True, fmt=".1f", annot_kws={"size": 7}, cbar_kws={"label": "Active cohort (%)"})
        ax.set(title="Monthly customer retention", xlabel="Months since first eligible purchase",
               ylabel="First purchase month")
        save(fig, "retention")
