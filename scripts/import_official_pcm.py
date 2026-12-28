"""
Merge Hong Kong PCM official EN + TC XML and upsert into MongoDB (Cosmos DB API).

Usage:
  pip install pymongo python-dotenv
  copy ..\\.env.example to ..\\.env and set COSMOS_CONNECTION_STRING
  python import_official_pcm.py --en path\\to\\list_of_pcm_en.xml --tc path\\to\\list_of_pcm_tc.xml
"""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")


def localized(en: str | None, zh: str | None, source: str | None = None) -> dict:
    return {"zh": zh or None, "en": en or None, "source": source}


def empty_supplementary_field() -> dict:
    return {"zh": None, "en": None, "source": None}


def parse_pcms(path: Path) -> list[ET.Element]:
    root = ET.parse(path).getroot()
    contents = root.find("contents")
    if contents is None:
        raise ValueError(f"No <contents> in {path}")
    return contents.findall("pcm")


def build_document(en_pcm: ET.Element, tc_pcm: ET.Element) -> dict:
    pcm_no = en_pcm.get("pcmNo")
    if pcm_no != tc_pcm.get("pcmNo"):
        raise ValueError(f"Mismatched pcmNo: {en_pcm.get('pcmNo')} vs {tc_pcm.get('pcmNo')}")

    en_dosage = en_pcm.find("dosage_forms").find("dosage")
    tc_dosage = tc_pcm.find("dosage_forms").find("dosage")

    packings = []
    en_packings = en_dosage.find("packings").findall("packing")
    tc_packings = tc_dosage.find("packings").findall("packing")
    for en_p, tc_p in zip(en_packings, tc_packings, strict=True):
        packings.append(
            {
                "id": en_p.get("id"),
                "description": localized(en_p.get("desc"), tc_p.get("desc"), "official"),
            }
        )

    ingredients_zh = tc_dosage.get("active_label")
    if ingredients_zh == "ONLY DISPLAYED IN CHINESE VERSION":
        ingredients_zh = None

    now = datetime.now(timezone.utc).isoformat()

    return {
        "_id": pcm_no,
        "pcmNo": pcm_no,
        "firstIssueDate": en_pcm.get("first_issue_date"),
        "official_fields": {
            "display.name": localized(en_pcm.get("productName"), tc_pcm.get("productName"), "official"),
            "display.brand": localized(en_pcm.get("productTM"), tc_pcm.get("productTM"), "official"),
            "display.dosageForm": localized(
                en_dosage.get("dosage_form"), tc_dosage.get("dosage_form"), "official"
            ),
            "display.ingredients": localized(None, ingredients_zh, "official"),
            "display.regHolder": localized(
                en_pcm.get("regHolderApplicant"),
                tc_pcm.get("regHolderApplicant"),
                "official",
            ),
            "display.packings": packings,
        },
        "official_meta": {
            "official.source": "Chinese Medicine Council of Hong Kong — list of proprietary Chinese medicines",
            "official.importedAt": now,
        },
        "on_insert": {
            "display.manufacturer": empty_supplementary_field(),
            "display.efficacy": empty_supplementary_field(),
            "display.contraindications": empty_supplementary_field(),
            "display.precautions": empty_supplementary_field(),
            "display.images": [],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--en", type=Path, required=True)
    parser.add_argument("--tc", type=Path, required=True)
    args = parser.parse_args()

    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

    en_pcms = parse_pcms(args.en)
    tc_pcms = parse_pcms(args.tc)
    if len(en_pcms) != len(tc_pcms):
        raise SystemExit(f"Count mismatch: EN {len(en_pcms)} vs TC {len(tc_pcms)}")

    ops: list[UpdateOne] = []
    for en_pcm, tc_pcm in zip(en_pcms, tc_pcms, strict=True):
        doc = build_document(en_pcm, tc_pcm)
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
                    "$setOnInsert": doc["on_insert"],
                },
                upsert=True,
            )
        )

    client = MongoClient(URI, tls=True)
    col = client[DB_NAME][COLLECTION]
    if ops:
        result = col.bulk_write(ops, ordered=False)
        print(
            f"Upserted {result.upserted_count}, modified {result.modified_count}, "
            f"matched {result.matched_count}"
        )
    client.close()


if __name__ == "__main__":
    main()
