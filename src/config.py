"""Source schema and repository paths."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce"
REVISION = "6e7f3d9b614655007f94dda9063ac3d5fb14fed9"
MIRROR = f"https://raw.githubusercontent.com/labzinho/dataset-olist/{REVISION}/data/"
TABLES = {
    "customers": "customers",
    "geolocation": "geolocation",
    "items": "order_items",
    "payments": "order_payments",
    "reviews": "order_reviews",
    "orders": "orders",
    "products": "products",
    "sellers": "sellers",
    "translation": None,
}
FILES = {
    table: f"olist_{name}_dataset.csv" if name else "product_category_name_translation.csv"
    for table, name in TABLES.items()
}
KEYS = {
    "customers": ["customer_id"], "items": ["order_id", "order_item_id"],
    "payments": ["order_id", "payment_sequential"], "orders": ["order_id"],
    "products": ["product_id"], "sellers": ["seller_id"],
    "translation": ["product_category_name"],
}
