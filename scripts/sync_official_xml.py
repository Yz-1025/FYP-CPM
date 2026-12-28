from __future__ import annotations

import argparse
import os
import time
from datetime import date, datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from official_files import download_official_xml, purge_old_downloads
from official_sync import run_sync

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")
AUDIT_COLLECTION = "pcm_official_changes"
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")


def connect():
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")
    client = MongoClient(URI, tls=True)
    db = client[DB_NAME]
    return client, db[COLLECTION], db[AUDIT_COLLECTION]


def run_with_retry(en_path: Path, tc_path: Path, col, audit_col, now: str) -> dict[str, int]:
    for attempt in range(6):
        try:
            return run_sync(en_path, tc_path, col, audit_col, now)
        except PyMongoError as exc:
            if "16500" not in str(exc) and "429" not in str(exc):
                raise
            time.sleep(3 + attempt * 3)
    raise SystemExit("Cosmos rate limit during official sync")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync official PCM XML into MongoDB")
    parser.add_argument("--en", type=Path)
    parser.add_argument("--tc", type=Path)
    args = parser.parse_args()

    started = datetime.now(timezone.utc)
    today = date.today()
    download_root = ROOT / "data" / "official"
    target_dir = download_root / today.isoformat()
    log_path = download_root / "sync.log"
    download_root.mkdir(parents=True, exist_ok=True)

    try:
        if args.en and args.tc:
            en_path, tc_path = args.en, args.tc
        else:
            en_path, tc_path = download_official_xml(target_dir)
        client, col, audit_col = connect()
        counts = run_with_retry(en_path, tc_path, col, audit_col, started.isoformat())
        client.close()
        deleted = purge_old_downloads(download_root, today=today, keep_days=30)
        line = (
            f"{started.isoformat()} ok added={counts['added']} updated={counts['updated']} "
            f"missing={counts['missing']} restored={counts['restored']} unchanged={counts['unchanged']} "
            f"deleted_files={len(deleted)}"
        )
        print(line)
        previous = log_path.read_text(encoding="utf-8") if log_path.exists() else ""
        log_path.write_text(previous + line + "\n", encoding="utf-8")
    except Exception as exc:
        line = f"{started.isoformat()} error {exc}"
        print(line)
        previous = log_path.read_text(encoding="utf-8") if log_path.exists() else ""
        log_path.write_text(previous + line + "\n", encoding="utf-8")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
