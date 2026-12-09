"""Read the original CSV schema without losing identifier formatting."""
from hashlib import file_digest
import json

import pandas as pd

from .config import FILES

HEADERS = {
    "customers": "customer_id customer_unique_id customer_zip_code_prefix customer_city customer_state",
    "orders": "order_id customer_id order_status order_purchase_timestamp order_approved_at order_delivered_carrier_date order_delivered_customer_date order_estimated_delivery_date",
    "items": "order_id order_item_id product_id seller_id shipping_limit_date price freight_value",
    "payments": "order_id payment_sequential payment_type payment_installments payment_value",
    "products": "product_id product_category_name product_name_lenght product_description_lenght product_photos_qty product_weight_g product_length_cm product_height_cm product_width_cm",
    "sellers": "seller_id seller_zip_code_prefix seller_city seller_state",
    "reviews": "review_id order_id review_score review_comment_title review_comment_message review_creation_date review_answer_timestamp",
    "geolocation": "geolocation_zip_code_prefix geolocation_lat geolocation_lng geolocation_city geolocation_state",
    "translation": "product_category_name product_category_name_english",
}


def load(raw):
    manifest = json.loads((raw / "manifest.json").read_text(encoding="utf-8"))
    tables = {}
    for name, filename in FILES.items():
        path = raw / filename
        with path.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != manifest["sha256"][filename]:
                raise ValueError(f"Checksum mismatch for {filename}")
        frame = pd.read_csv(path, dtype="string", keep_default_na=False, na_values=[""])
        if list(frame) != HEADERS[name].split() or frame.empty:
            raise ValueError(f"Invalid columns or empty CSV: {filename}")
        tables[name] = frame
    return tables, manifest
