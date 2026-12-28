from __future__ import annotations

import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from official_common import localized, normalize_ingredients, to_simplified


def parse_pcm_xml(path: Path) -> dict[str, dict]:
    root = ET.parse(path).getroot()
    contents = root.find("contents")
    if contents is None:
        raise ValueError(f"No <contents> in {path}")

    records: dict[str, dict] = {}
    for pcm in contents.findall("pcm"):
        pcm_no = (pcm.get("pcmNo") or "").strip()
        if not pcm_no:
            raise ValueError(f"Missing pcmNo in {path}")
        dosage = pcm.find("dosage_forms").find("dosage")
        packings = []
        packings_node = dosage.find("packings")
        if packings_node is not None:
            for packing in packings_node.findall("packing"):
                packings.append(
                    {
                        "id": packing.get("id"),
                        "desc": packing.get("desc") or "",
                    }
                )
        records[pcm_no] = {
            "pcmNo": pcm_no,
            "productName": pcm.get("productName") or "",
            "trademark": pcm.get("productTM") or "",
            "regHolder": pcm.get("regHolderApplicant") or "",
            "firstIssueDate": pcm.get("first_issue_date") or "",
            "dosageForm": dosage.get("dosage_form") or "",
            "ingredients": dosage.get("active_label") or "",
            "packings": packings,
        }
    return records


def _merge_packings(en_packings: list[dict], tc_packings: list[dict]) -> list[dict]:
    tc_by_id = {item["id"]: item for item in tc_packings}
    merged = []
    for en_packing in en_packings:
        packing_id = en_packing["id"]
        tc_packing = tc_by_id.get(packing_id)
        if tc_packing is None:
            raise ValueError(f"Missing TC packing {packing_id}")
        tc_desc = tc_packing["desc"]
        merged.append(
            {
                "id": packing_id,
                "description": localized(
                    en_packing["desc"] or None,
                    tc_desc or None,
                    to_simplified(tc_desc),
                    "official",
                ),
            }
        )
    if len(merged) != len(tc_packings):
        raise ValueError("Packing count mismatch")
    return merged


def merge_official_records(en_map: dict[str, dict], tc_map: dict[str, dict]) -> dict[str, dict]:
    if set(en_map) != set(tc_map):
        raise ValueError("EN/TC pcmNo sets do not match")

    merged: dict[str, dict] = {}
    for pcm_no in sorted(en_map):
        en = en_map[pcm_no]
        tc = tc_map[pcm_no]
        ingredients_en = normalize_ingredients(en["ingredients"])
        ingredients_tc = normalize_ingredients(tc["ingredients"])
        merged[pcm_no] = {
            "pcmNo": pcm_no,
            "firstIssueDate": en["firstIssueDate"] or tc["firstIssueDate"],
            "name": localized(en["productName"], tc["productName"], to_simplified(tc["productName"]), "official"),
            "trademark": localized(en["trademark"], tc["trademark"], to_simplified(tc["trademark"]), "official"),
            "dosageForm": localized(en["dosageForm"], tc["dosageForm"], to_simplified(tc["dosageForm"]), "official"),
            "ingredients": localized(ingredients_en, ingredients_tc, to_simplified(ingredients_tc), "official"),
            "regHolder": localized(en["regHolder"], tc["regHolder"], to_simplified(tc["regHolder"]), "official"),
            "packings": _merge_packings(en["packings"], tc["packings"]),
        }
    return merged


def content_hash(record: dict) -> str:
    payload = {
        "pcmNo": record["pcmNo"],
        "firstIssueDate": record["firstIssueDate"],
        "name": record["name"],
        "trademark": record["trademark"],
        "dosageForm": record["dosageForm"],
        "ingredients": record["ingredients"],
        "regHolder": record["regHolder"],
        "packings": record["packings"],
    }
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()
