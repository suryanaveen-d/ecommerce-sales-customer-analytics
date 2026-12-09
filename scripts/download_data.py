"""Fetch the pinned teaching mirror, or register manually placed Kaggle CSVs."""
import argparse
from datetime import datetime, timezone
from hashlib import file_digest
import gzip
import json
from pathlib import Path
import shutil
from urllib.request import urlopen

from src.config import FILES, MIRROR, ROOT, SOURCE


def acquire(raw: Path, manual: bool) -> None:
    raw.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for filename in FILES.values():
        path = raw / filename
        if not manual:
            temporary = path.with_suffix(".part")
            try:
                with urlopen(MIRROR + filename + ".gz", timeout=90) as response:
                    with gzip.GzipFile(fileobj=response) as archive, temporary.open("wb") as target:
                        shutil.copyfileobj(archive, target)
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
        if not path.is_file():
            raise FileNotFoundError(f"Place the original CSV at {path}")
        with path.open("rb") as stream:
            manifest[filename] = file_digest(stream, "sha256").hexdigest()
    (raw / "manifest.json").write_text(json.dumps({
        "publisher_url": SOURCE, "retrieval_url": SOURCE if manual else MIRROR,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "manual registration" if manual else "pinned teaching mirror",
        "license": "CC BY-NC-SA 4.0", "sha256": manifest,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--manual", action="store_true")
    args = parser.parse_args()
    acquire(args.raw, args.manual)
