from __future__ import annotations

import time
from pathlib import Path

from pymongo import UpdateOne
from pymongo.errors import PyMongoError

from official_common import on_insert_fields
from official_xml import content_hash, merge_official_records, parse_pcm_xml


OFFICIAL_SOURCE = "Chinese Medicine Council of Hong Kong — list of proprietary Chinese medicines"


def official_snapshot(doc: dict) -> dict:
    display = doc.get("display") or {}
    return {
        "pcmNo": doc.get("pcmNo"),
        "firstIssueDate": doc.get("firstIssueDate"),
        "name": display.get("name"),
        "trademark": display.get("trademark"),
        "dosageForm": display.get("dosageForm"),
        "ingredients": display.get("ingredients"),
        "regHolder": display.get("regHolder"),
        "packings": [
            {"id": packing.get("id"), "description": packing.get("description")}
            for packing in (display.get("packings") or [])
        ],
    }


def classify_changes(xml_records: dict[str, dict], db_docs: dict[str, dict]) -> list[dict]:
    changes: list[dict] = []
    xml_ids = set(xml_records)
    db_ids = set(db_docs)

    for pcm_no in sorted(xml_ids - db_ids):
        changes.append(
            {
                "pcmNo": pcm_no,
                "type": "added",
                "before": None,
                "after": xml_records[pcm_no],
            }
        )

    for pcm_no in sorted(xml_ids & db_ids):
        xml_record = xml_records[pcm_no]
        db_doc = db_docs[pcm_no]
        status = ((db_doc.get("official") or {}).get("status")) or "active"
        previous_hash = (db_doc.get("official") or {}).get("contentHash")
        current_hash = content_hash(xml_record)
        before = official_snapshot(db_doc)
        if status == "missing":
            change_type = "restored"
        elif previous_hash != current_hash:
            change_type = "updated"
        else:
            change_type = "unchanged"
        changes.append(
            {
                "pcmNo": pcm_no,
                "type": change_type,
                "before": before,
                "after": xml_record,
            }
        )

    for pcm_no in sorted(db_ids - xml_ids):
        db_doc = db_docs[pcm_no]
        status = ((db_doc.get("official") or {}).get("status")) or "active"
        if status == "missing":
            continue
        changes.append(
            {
                "pcmNo": pcm_no,
                "type": "missing",
                "before": official_snapshot(db_doc),
                "after": None,
            }
        )

    return changes


def merge_packings_preserving_images(official_packings: list[dict], existing_packings: list[dict] | None) -> list[dict]:
    existing_by_id = {packing.get("id"): packing for packing in (existing_packings or [])}
    merged = []
    for packing in official_packings:
        item = {
            "id": packing.get("id"),
            "description": packing.get("description"),
        }
        previous = existing_by_id.get(packing.get("id")) or {}
        if "images" in previous:
            item["images"] = previous["images"]
        merged.append(item)
    return merged


def build_product_update(change: dict, now: str, existing_doc: dict | None = None) -> dict | None:
    change_type = change["type"]
    if change_type == "missing":
        return {
            "$set": {
                "official.status": "missing",
                "official.importedAt": now,
            }
        }

    if change_type == "unchanged":
        return {
            "$set": {
                "official.lastSeenAt": now,
            }
        }

    record = change["after"]
    existing_packings = ((existing_doc or {}).get("display") or {}).get("packings")
    set_fields = {
        "pcmNo": record["pcmNo"],
        "firstIssueDate": record["firstIssueDate"],
        "display.name": record["name"],
        "display.trademark": record["trademark"],
        "display.dosageForm": record["dosageForm"],
        "display.ingredients": record["ingredients"],
        "display.regHolder": record["regHolder"],
        "display.packings": merge_packings_preserving_images(record["packings"], existing_packings),
        "official.status": "active",
        "official.lastSeenAt": now,
        "official.importedAt": now,
        "official.contentHash": content_hash(record),
        "official.source": OFFICIAL_SOURCE,
        "official.format": "xml",
    }
    update = {"$set": set_fields}
    if change_type == "added":
        update["$set"]["_id"] = record["pcmNo"]
        update["$setOnInsert"] = on_insert_fields()
    return update


def load_db_docs(col) -> dict[str, dict]:
    return {
        doc["pcmNo"]: doc
        for doc in col.find(
            {},
            {"display.images": 1, "display": 1, "pcmNo": 1, "firstIssueDate": 1, "official": 1},
        )
    }


def apply_changes(
    col,
    audit_col,
    changes: list[dict],
    now: str,
    db_docs: dict[str, dict] | None = None,
) -> dict[str, int]:
    counts = {"added": 0, "updated": 0, "missing": 0, "restored": 0, "unchanged": 0}
    ops = []
    audit_rows = []
    existing_docs = db_docs or {}
    for change in changes:
        counts[change["type"]] += 1
        update = build_product_update(change, now, existing_docs.get(change["pcmNo"]))
        if update is None:
            continue
        ops.append(UpdateOne({"pcmNo": change["pcmNo"]}, update, upsert=change["type"] == "added"))
        if change["type"] != "unchanged":
            audit_rows.append(
                {
                    "pcmNo": change["pcmNo"],
                    "type": change["type"],
                    "before": change["before"],
                    "after": change["after"],
                    "syncedAt": now,
                }
            )
    chunk_size = 25
    for start in range(0, len(ops), chunk_size):
        chunk = ops[start : start + chunk_size]
        for attempt in range(6):
            try:
                col.bulk_write(chunk, ordered=False)
                break
            except PyMongoError as exc:
                if "16500" not in str(exc) and "429" not in str(exc):
                    raise
                time.sleep(3 + attempt * 3)
        else:
            raise RuntimeError(f"Cosmos rate limit at record {start}")
        time.sleep(2.0)
    for start in range(0, len(audit_rows), chunk_size):
        chunk = audit_rows[start : start + chunk_size]
        for attempt in range(6):
            try:
                audit_col.insert_many(chunk)
                break
            except PyMongoError as exc:
                if "16500" not in str(exc) and "429" not in str(exc):
                    raise
                time.sleep(3 + attempt * 3)
        else:
            raise RuntimeError(f"Cosmos rate limit at audit record {start}")
        time.sleep(2.0)
    return counts


def run_sync(en_path: Path, tc_path: Path, col, audit_col, now: str) -> dict[str, int]:
    xml_records = merge_official_records(parse_pcm_xml(en_path), parse_pcm_xml(tc_path))
    db_docs = load_db_docs(col)
    changes = classify_changes(xml_records, db_docs)
    return apply_changes(col, audit_col, changes, now, db_docs)

