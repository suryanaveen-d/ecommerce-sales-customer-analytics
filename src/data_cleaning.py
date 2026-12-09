"""Validate critical fields, preserve optional nulls, and audit each transformation."""
from decimal import Decimal

import pandas as pd

from .config import KEYS

MONEY = {"price": "price_cents", "freight_value": "freight_cents", "payment_value": "payment_cents"}
INTEGERS = {"order_item_id", "payment_sequential", "payment_installments", "review_score",
            "product_name_lenght", "product_description_lenght", "product_photos_qty",
            "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"}


def profile(frame):
    return {"rows": len(frame), "columns": {c: {"dtype": str(frame[c].dtype),
            "missing": int(frame[c].isna().sum())} for c in frame},
            "exact_duplicates": int(frame.duplicated().sum())}


def to_cents(series):
    def convert(value):
        cents = Decimal(value) * 100
        if not cents.is_finite() or cents < 0 or cents != cents.to_integral_value():
            raise ValueError(f"Invalid currency amount: {value}")
        return int(cents)
    if series.isna().any():
        raise ValueError("Missing currency")
    return series.map(convert).astype("int64")


def clean_table(name, raw):
    frame = raw.copy()
    for col in frame:
        if col.endswith(("_city", "_state")) or col in {"order_status", "payment_type"}:
            frame[col] = frame[col].str.strip()
            frame[col] = frame[col].str.upper() if col.endswith("_state") else frame[col].str.lower()
        if col.endswith(("zip_code_prefix",)):
            frame[col] = frame[col].str.zfill(5)
        if "_date" in col or col.endswith(("_timestamp", "_at")):
            frame[col] = pd.to_datetime(frame[col], format="%Y-%m-%d %H:%M:%S", errors="raise")
        if col in INTEGERS:
            frame[col] = pd.to_numeric(frame[col], errors="raise").astype("Int64")
        if col in MONEY:
            frame[MONEY[col]] = to_cents(frame.pop(col))
        if col in {"geolocation_lat", "geolocation_lng"}:
            frame[col] = pd.to_numeric(frame[col], errors="raise")
    frame = frame.drop_duplicates().reset_index(drop=True)
    keys = KEYS.get(name, [])
    required = keys + {
        "customers": ["customer_unique_id", "customer_city", "customer_state"],
        "items": ["product_id", "seller_id"],
        "orders": ["customer_id", "order_status", "order_purchase_timestamp"],
        "payments": ["payment_type", "payment_installments"],
        "reviews": ["order_id", "review_id"],
    }.get(name, [])
    if required and (frame[required].isna() | frame[required].eq("")).any().any():
        raise ValueError(f"{name}: missing critical fields")
    if keys and frame.duplicated(keys).any():
        raise ValueError(f"{name}: conflicting primary key")
    return frame


def clean(tables):
    before = {name: profile(frame) for name, frame in tables.items()}
    cleaned = {name: clean_table(name, frame) for name, frame in tables.items()}
    after = {name: profile(frame) for name, frame in cleaned.items()}
    return cleaned, {"before": before, "after": after,
                     "removed_duplicates": {name: before[name]["rows"] - after[name]["rows"]
                                            for name in before}}
