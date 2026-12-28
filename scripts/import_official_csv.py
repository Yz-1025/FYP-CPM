"""
Import official PCM registry from CMCHK search-results-download CSV (en / tc / sc).

Usage:
  pip install pymongo python-dotenv
  python import_official_csv.py ^
    --en "C:\\Users\\yz\\Downloads\\search-results-download_en.csv" ^
    --tc "C:\\Users\\yz\\Downloads\\search-results-download_tc.csv" ^
    --sc "C:\\Users\\yz\\Downloads\\search-results-download_sc.csv"
"""

from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path

import time

from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne
from pymongo.errors import PyMongoError
import zhconv

from official_common import (
    localized,
    merge_packings,
    normalize_ingredients,
    official_meta,
    on_insert_fields,
)

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")


def load_csv_rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))

    records: list[dict] = []
    for row in rows:
        if len(row) < 7 or not row[6].strip().startswith("HKC-"):
            continue
        records.append(
            {
                "pcmNo": row[6].strip(),
                "productName": row[3].strip(),
                "trademark": row[4].strip(),
                "regHolder": row[5].strip(),
                "dosageForm": row[8].strip() if len(row) > 8 else "",
                "packSize": row[9].strip() if len(row) > 9 else "",
                "firstIssueDate": row[10].strip() if len(row) > 10 else "",
                "ingredients": row[11].strip() if len(row) > 11 else "",
            }
        )
    return records


def to_simplified(text: str | None) -> str | None:
    if not text:
        return None
    return zhconv.convert(text, "zh-cn")


def simplified_record(tc: dict, sc: dict) -> dict:
    """The SC export repeats Traditional Chinese in the product cells. Convert those."""
    converted = {}
    for key in ("productName", "trademark", "regHolder", "dosageForm", "packSize", "ingredients"):
        sc_value = (sc.get(key) or "").strip()
        tc_value = (tc.get(key) or "").strip()
        if not sc_value or sc_value == tc_value:
            converted[key] = to_simplified(tc_value) or ""
        else:
            converted[key] = sc_value
    return converted


def build_update(en: dict, tc: dict, sc: dict) -> dict:
    pcm_no = en["pcmNo"]
    if pcm_no != tc["pcmNo"] or pcm_no != sc["pcmNo"]:
        raise ValueError(f"Mismatched pcmNo around {pcm_no}")

    sc_text = simplified_record(tc, sc)
    ingredients_en = normalize_ingredients(en["ingredients"])
    ingredients_tc = normalize_ingredients(tc["ingredients"])
    ingredients_sc = normalize_ingredients(sc_text["ingredients"])

    return {
        "_id": pcm_no,
        "pcmNo": pcm_no,
        "firstIssueDate": en["firstIssueDate"] or tc["firstIssueDate"] or sc["firstIssueDate"],
        "official_fields": {
            "display.name": localized(en["productName"], tc["productName"], sc_text["productName"], "official"),
            "display.trademark": localized(en["trademark"], tc["trademark"], sc_text["trademark"], "official"),
            "display.dosageForm": localized(
                en["dosageForm"], tc["dosageForm"], sc_text["dosageForm"], "official"
            ),
            "display.ingredients": localized(ingredients_en, ingredients_tc, ingredients_sc, "official"),
            "display.regHolder": localized(en["regHolder"], tc["regHolder"], sc_text["regHolder"], "official"),
            "display.packings": merge_packings(en["packSize"], tc["packSize"], sc_text["packSize"]),
        },
        "official_meta": official_meta(),
        "on_insert": on_insert_fields(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Import official PCM CSV (en/tc/sc) into MongoDB")
    parser.add_argument("--en", type=Path, required=True)
    parser.add_argument("--tc", type=Path, required=True)
    parser.add_argument("--sc", type=Path, required=True)
    parser.add_argument("--start", type=int, default=0, help="Resume from this record index")
    args = parser.parse_args()

    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

    en_rows = load_csv_rows(args.en)
    tc_rows = load_csv_rows(args.tc)
    sc_rows = load_csv_rows(args.sc)

    if not (len(en_rows) == len(tc_rows) == len(sc_rows)):
        raise SystemExit(
            f"Count mismatch: EN {len(en_rows)}, TC {len(tc_rows)}, SC {len(sc_rows)}"
        )

    ops: list[UpdateOne] = []
    for en, tc, sc in zip(en_rows, tc_rows, sc_rows, strict=True):
        doc = build_update(en, tc, sc)
        ops.append(
            UpdateOne(
                {"pcmNo": doc["pcmNo"]},
                {
                    "$set": {
                        "_id": doc["_id"],
                        "pcmNo": doc["pcmNo"],
                        "firstIssueDate": doc["firstIssueDate"],
                        **doc["official_fields"],
                        **doc["official_meta"],
                    },
                    "$unset": {
                        "display.manufacturer": "",
                        "display.brand": "",
                    },
                    "$setOnInsert": doc["on_insert"],
                },
                upsert=True,
            )
        )

    client = MongoClient(URI, tls=True)
    col = client[DB_NAME][COLLECTION]
    upserted = modified = matched = 0
    chunk_size = 25
    begin = max(0, args.start)
    for start in range(begin, len(ops), chunk_size):
        chunk = ops[start : start + chunk_size]
        for attempt in range(6):
            try:
                result = col.bulk_write(chunk, ordered=False)
                break
            except PyMongoError as exc:
                if "16500" not in str(exc) and "429" not in str(exc):
                    raise
                time.sleep(3 + attempt * 3)
        else:
            raise SystemExit(f"Cosmos rate limit at record {start}")
        upserted += result.upserted_count
        modified += result.modified_count
        matched += result.matched_count
        print(f"Wrote {min(start + chunk_size, len(ops))}/{len(ops)}")
        time.sleep(2.0)
    print(f"Records prepared: {len(ops)}")
    print(f"Upserted {upserted}, modified {modified}, matched {matched}")
    for doc in col.find(
        {"retail.mannings.sku": {"$exists": True}},
        {"pcmNo": 1, "display.precautions.zh": 1, "display.storage.zh": 1},
    ):
        fields = {}
        disclaimer = ((doc.get("display") or {}).get("precautions") or {}).get("zh")
        storage = ((doc.get("display") or {}).get("storage") or {}).get("zh")
        if disclaimer:
            fields["display.precautions.sc"] = to_simplified(disclaimer)
        if storage:
            fields["display.storage.sc"] = to_simplified(storage)
        if fields:
            col.update_one({"pcmNo": doc["pcmNo"]}, {"$set": fields})
    client.close()


if __name__ == "__main__":
    main()
