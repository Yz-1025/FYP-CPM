from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")
DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")


def main() -> None:
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = ROOT / "data" / "backups"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"cpm_products-{stamp}.json"
    client = MongoClient(URI, tls=True)
    docs = list(client[DB_NAME][COLLECTION].find({}))
    out_path.write_text(json.dumps(docs, ensure_ascii=False, default=str), encoding="utf-8")
    client.close()
    print(f"Wrote {len(docs)} documents to {out_path}")


if __name__ == "__main__":
    main()
