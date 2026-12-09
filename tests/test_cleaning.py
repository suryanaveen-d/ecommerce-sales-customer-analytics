from hashlib import file_digest
import json

import pandas as pd
import pytest

from src.config import FILES
from src.data_cleaning import clean_table, to_cents
from src.data_loader import HEADERS, load


def test_load_validates_manifest_and_schema(tmp_path):
    sha = {}
    for name, filename in FILES.items():
        path = tmp_path / filename
        header = HEADERS[name].split()
        path.write_text(",".join(header) + "\n" + ",".join(["00001"] * len(header)) + "\n")
        with path.open("rb") as file:
            sha[filename] = file_digest(file, "sha256").hexdigest()
    (tmp_path / "manifest.json").write_text(json.dumps({"sha256": sha}))
    tables, _ = load(tmp_path)
    assert tables["customers"].customer_zip_code_prefix.iloc[0] == "00001"
    (tmp_path / FILES["customers"]).write_text("corrupted")
    with pytest.raises(ValueError, match="Checksum"):
        load(tmp_path)


def test_dedup_and_nullable_dates():
    raw = pd.DataFrame([["o1", "c1", " Delivered ", "2018-01-01 00:00:00", None]] * 2,
        columns=["order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_approved_at"],
        dtype="string")
    cleaned = clean_table("orders", raw)
    assert len(cleaned) == 1
    assert cleaned.order_status.iloc[0] == "delivered"
    assert cleaned.order_purchase_timestamp.iloc[0] == pd.Timestamp("2018-01-01")
    assert cleaned.order_approved_at.isna().all()
    raw.loc[1, "order_status"] = "canceled"
    with pytest.raises(ValueError, match="conflicting"):
        clean_table("orders", raw)
    raw.loc[1, "order_id"] = pd.NA
    with pytest.raises(ValueError, match="missing critical"):
        clean_table("orders", raw)


def test_money_exact():
    assert to_cents(pd.Series(["0.29", "199.9", "6735"])).tolist() == [29, 19990, 673500]


@pytest.mark.parametrize("invalid", ["-1", "1.001", "NaN", None])
def test_invalid_money(invalid):
    with pytest.raises(ValueError):
        to_cents(pd.Series([invalid]))
