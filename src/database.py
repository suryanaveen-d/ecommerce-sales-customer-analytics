"""Build an indexed SQLite database and run named analytical queries."""
from contextlib import closing
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

import pandas as pd

from .config import KEYS, ROOT

RELATIONS = {
    "orders": {"customer_id": "customers"},
    "items": {"order_id": "orders", "product_id": "products", "seller_id": "sellers"},
    "payments": {"order_id": "orders"}, "reviews": {"order_id": "orders"},
}
ORDER = ["customers", "sellers", "products", "translation", "geolocation",
         "orders", "items", "payments", "reviews"]


def build(path: Path, tables):
    with TemporaryDirectory(dir=path.parent) as temporary:
        staged = Path(temporary) / path.name
        with closing(sqlite3.connect(staged)) as db:
            db.execute("PRAGMA foreign_keys = ON")
            for name in ORDER:
                frame = tables[name]
                keys = KEYS.get(name, [])
                relations = RELATIONS.get(name, {})
                columns = []
                for col, dtype in frame.dtypes.items():
                    sql_type = ("INTEGER" if pd.api.types.is_integer_dtype(dtype) else
                                "REAL" if pd.api.types.is_float_dtype(dtype) else "TEXT")
                    columns.append(f'"{col}" {sql_type}' + (" NOT NULL" if col in keys or col in relations else ""))
                if keys:
                    columns.append(f"PRIMARY KEY ({', '.join(keys)})")
                columns.extend(f"FOREIGN KEY ({col}) REFERENCES {parent}({col})"
                               for col, parent in relations.items())
                db.execute(f"CREATE TABLE {name} ({', '.join(columns)})")
                frame.to_sql(name, db, if_exists="append", index=False, chunksize=10_000)
                for col in relations:
                    db.execute(f"CREATE INDEX ix_{name}_{col} ON {name}({col})")
            db.executescript((ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
            if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("SQLite integrity check failed")
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("SQLite foreign key check failed")
            db.commit()
        staged.replace(path)


def catalog():
    for path in sorted((ROOT / "sql").glob("*_analysis.sql")):
        blocks = re.split(r"^-- name: (\w+) \| (.+)\n", path.read_text(encoding="utf-8"), flags=re.M)
        for name, purpose, statement in zip(blocks[1::3], blocks[2::3], blocks[3::3], strict=True):
            yield name, purpose, statement.strip()


def run_queries(db):
    return {name: pd.read_sql_query(sql, db) for name, _, sql in catalog()}
