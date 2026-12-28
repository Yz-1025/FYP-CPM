# Official PCM Daily Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Download the official CMCHK English and Traditional Chinese XML lists every day, sync verified registration changes into Cosmos DB, keep an audit trail, and delete project-local XML/CSV downloads older than 30 days.

**Architecture:** A Python job in `scripts/` downloads both XML files into `data/official/YYYY-MM-DD/`, merges records by `pcmNo`, converts Traditional Chinese official fields to Simplified Chinese, diffs against `cpm_products`, writes official fields only, records changes in `pcm_official_changes`, and logs the run. Supplementary crawler fields are never overwritten. The Express API returns `official.status`; the frontend does not display it in this phase.

**Tech Stack:** Python 3, pymongo, python-dotenv, zhconv, pytest, existing Node/Express API, Azure Cosmos DB for MongoDB (RU), Windows Task Scheduler.

## Global Constraints

- Daily source is official XML: `https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_en.xml` and `https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_tc.xml`.
- There is no official Simplified Chinese XML. Convert Traditional Chinese official fields to Simplified Chinese with `zhconv`.
- Product primary key remains `pcmNo`, also used as MongoDB `_id`.
- Official display fields stay `{ zh, en, sc, source }` with `source: "official"`.
- Auto-apply official field changes and write an audit record.
- Records missing from the latest official list stay in the database with `official.status = "missing"`.
- Do not overwrite images, efficacy, contraindications, precautions, storage, notes, or source links.
- Keep downloaded XML and CSV under `data/official/` for 30 days, then delete them. Do not delete files in `Downloads` or other folders.
- Database products and change records are not deleted by the 30-day file rule.
- If download fails, XML is invalid, or EN/TC `pcmNo` sets do not match, abort the run and leave the database unchanged.
- Retry Cosmos 429 / 16500 the same way as `scripts/import_official_csv.py`.
- First live sync happens only after a database backup.
- Do not deploy to Azure in this plan.
- Do not change search, category, or detail-page layout.
- `.gitignore` currently ignores `scripts/`. Stop ignoring `scripts/` so the new job can be committed. Keep ignoring `__pycache__/` and `*.pyc`.
- Commit steps run only when the user has asked for commits. If the user has not asked, skip the commit step and continue.

## File Structure

- Create: `scripts/official_xml.py` — parse and merge EN/TC XML, convert SC, compute content hash.
- Create: `scripts/official_sync.py` — classify changes, build Mongo updates, write products and audit rows.
- Create: `scripts/official_files.py` — download XML, save dated copies, delete files older than 30 days.
- Create: `scripts/sync_official_xml.py` — CLI entry point and run log.
- Create: `scripts/backup_cpm.py` — dump `cpm_products` to `data/backups/` before the first live sync.
- Create: `scripts/tests/fixtures/list_of_pcm_en.xml` and `scripts/tests/fixtures/list_of_pcm_tc.xml`.
- Create: `scripts/tests/test_official_xml.py`, `scripts/tests/test_official_sync.py`, `scripts/tests/test_official_files.py`.
- Modify: `scripts/official_common.py` — add `to_simplified()`.
- Modify: `scripts/requirements.txt` — add `pytest`.
- Modify: `backend/src/mapProduct.js` — return `officialStatus`.
- Modify: `docs/DATA_MODEL.md`, `docs/AZURE_COSMOS_SETUP.md`, `README.md`.
- Modify: `.gitignore` — un-ignore `scripts/`, ignore `data/official/` and `data/backups/`.
- Keep: `scripts/import_official_csv.py` and `scripts/import_official_pcm.py` as fallback importers.

---

### Task 1: Track scripts and add pytest

**Files:**
- Modify: `.gitignore`
- Modify: `scripts/requirements.txt`
- Create: `scripts/tests/test_smoke.py`

**Interfaces:**
- Consumes: none
- Produces: `pytest` runnable from `scripts/`; `scripts/` no longer gitignored

- [ ] **Step 1: Write the failing test**

Create `scripts/tests/test_smoke.py`:

```python
def test_pytest_runs():
    assert True
```

- [ ] **Step 2: Run test to verify it fails**

Run from `C:\Users\yz\Desktop\FYP\scripts`:

```powershell
python -m pytest tests/test_smoke.py -v
```

Expected: FAIL with `No module named pytest` if pytest is not installed.

- [ ] **Step 3: Write minimal implementation**

Replace `.gitignore` with:

```
node_modules/
dist/
.env
.DS_Store
*.log
frontend/dist/
_extracted_*.txt
__pycache__/
*.pyc
data/official/
data/backups/
```

Replace `scripts/requirements.txt` with:

```
pymongo>=4.10.0
python-dotenv>=1.0.0
zhconv>=1.4.3
pytest>=8.0.0
```

Install:

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
pip install -r requirements.txt
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_smoke.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```powershell
git add .gitignore scripts/requirements.txt scripts/tests/test_smoke.py
git commit -m "chore: track scripts and add pytest for official sync"
```

---

### Task 2: Parse and merge official XML

**Files:**
- Modify: `scripts/official_common.py`
- Create: `scripts/official_xml.py`
- Create: `scripts/tests/fixtures/list_of_pcm_en.xml`
- Create: `scripts/tests/fixtures/list_of_pcm_tc.xml`
- Create: `scripts/tests/test_official_xml.py`

**Interfaces:**
- Consumes: `localized()`, `normalize_ingredients()`, `empty_supplementary_field()` from `scripts/official_common.py`
- Produces:
  - `to_simplified(text: str | None) -> str | None`
  - `parse_pcm_xml(path: Path) -> dict[str, dict]`
  - `merge_official_records(en_map: dict, tc_map: dict) -> dict[str, dict]`
  - `content_hash(record: dict) -> str`
  - Merged record keys: `pcmNo`, `firstIssueDate`, `name`, `trademark`, `dosageForm`, `ingredients`, `regHolder`, `packings`

- [ ] **Step 1: Write the failing test**

Create `scripts/tests/fixtures/list_of_pcm_en.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<cmdListOfProprietaryChineseMedicine>
  <contents>
    <pcm productName="YANG YIN QING FEI" productTM="GREAT WALL BRAND" regHolderApplicant="MING WAH (H.K.) ENTERPRISE LIMITED" pcmNo="HKC-00008" first_issue_date="2008-03-31">
      <dosage_forms>
        <dosage id="1" dosage_form_id="12" dosage_form="syrup" active_label="ONLY DISPLAYED IN CHINESE VERSION">
          <packings>
            <packing id="01" desc="1 bottle per box, 120ml per bottle" />
          </packings>
        </dosage>
      </dosage_forms>
      <combined_dosage />
    </pcm>
    <pcm productName="SAMPLE PILLS" productTM="SAMPLE BRAND" regHolderApplicant="SAMPLE LIMITED" pcmNo="HKC-00009" first_issue_date="2009-01-01">
      <dosage_forms>
        <dosage id="1" dosage_form_id="1" dosage_form="pill" active_label="ONLY DISPLAYED IN CHINESE VERSION">
          <packings>
            <packing id="01" desc="10 pills per bottle" />
            <packing id="02" desc="20 pills per bottle" />
          </packings>
        </dosage>
      </dosage_forms>
      <combined_dosage />
    </pcm>
  </contents>
</cmdListOfProprietaryChineseMedicine>
```

Create `scripts/tests/fixtures/list_of_pcm_tc.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<cmdListOfProprietaryChineseMedicine>
  <contents>
    <pcm productName="養陰清肺糖漿" productTM="長城牌" regHolderApplicant="明華(香港)企業有限公司" pcmNo="HKC-00008" first_issue_date="2008-03-31">
      <dosage_forms>
        <dosage id="1" dosage_form_id="12" dosage_form="糖漿劑" active_label="地黃，玄參，麥冬，牡丹皮，川貝母，白芍等">
          <packings>
            <packing id="01" desc="每盒1瓶，每瓶120毫升" />
          </packings>
        </dosage>
      </dosage_forms>
      <combined_dosage />
    </pcm>
    <pcm productName="樣品丸" productTM="樣品牌" regHolderApplicant="樣品有限公司" pcmNo="HKC-00009" first_issue_date="2009-01-01">
      <dosage_forms>
        <dosage id="1" dosage_form_id="1" dosage_form="丸劑" active_label="當歸，川芎">
          <packings>
            <packing id="01" desc="每瓶10粒" />
            <packing id="02" desc="每瓶20粒" />
          </packings>
        </dosage>
      </dosage_forms>
      <combined_dosage />
    </pcm>
  </contents>
</cmdListOfProprietaryChineseMedicine>
```

Create `scripts/tests/test_official_xml.py`:

```python
from pathlib import Path

from official_xml import content_hash, merge_official_records, parse_pcm_xml

FIXTURES = Path(__file__).parent / "fixtures"


def test_merge_converts_simplified_and_keeps_packings():
    en_map = parse_pcm_xml(FIXTURES / "list_of_pcm_en.xml")
    tc_map = parse_pcm_xml(FIXTURES / "list_of_pcm_tc.xml")
    merged = merge_official_records(en_map, tc_map)

    record = merged["HKC-00008"]
    assert record["name"]["zh"] == "養陰清肺糖漿"
    assert record["name"]["en"] == "YANG YIN QING FEI"
    assert record["name"]["sc"] == "养阴清肺糖浆"
    assert record["ingredients"]["zh"] == "地黃，玄參，麥冬，牡丹皮，川貝母，白芍等"
    assert record["ingredients"]["en"] is None
    assert record["ingredients"]["sc"] == "地黄，玄参，麦冬，牡丹皮，川贝母，白芍等"
    assert record["packings"][0]["description"]["sc"] == "每盒1瓶，每瓶120毫升"
    assert len(merged["HKC-00009"]["packings"]) == 2


def test_merge_rejects_mismatched_pcm_numbers():
    en_map = parse_pcm_xml(FIXTURES / "list_of_pcm_en.xml")
    tc_map = parse_pcm_xml(FIXTURES / "list_of_pcm_tc.xml")
    tc_map.pop("HKC-00009")
    try:
        merge_official_records(en_map, tc_map)
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "pcmNo" in str(exc)


def test_content_hash_changes_when_name_changes():
    en_map = parse_pcm_xml(FIXTURES / "list_of_pcm_en.xml")
    tc_map = parse_pcm_xml(FIXTURES / "list_of_pcm_tc.xml")
    merged = merge_official_records(en_map, tc_map)
    original = content_hash(merged["HKC-00008"])
    merged["HKC-00008"]["name"]["zh"] = "改名"
    assert content_hash(merged["HKC-00008"]) != original
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_xml.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'official_xml'`

- [ ] **Step 3: Write minimal implementation**

Add to `scripts/official_common.py`:

```python
from zhconv import convert as zhconv_convert


def to_simplified(text: str | None) -> str | None:
    if not text:
        return None
    return zhconv_convert(text, "zh-cn")
```

Create `scripts/official_xml.py`:

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_xml.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```powershell
git add scripts/official_common.py scripts/official_xml.py scripts/tests/fixtures scripts/tests/test_official_xml.py
git commit -m "feat: parse and merge official PCM XML"
```

---

### Task 3: Classify added, updated, missing, and restored records

**Files:**
- Create: `scripts/official_sync.py`
- Create: `scripts/tests/test_official_sync.py`

**Interfaces:**
- Consumes: merged records and `content_hash()` from Task 2
- Produces:
  - `classify_changes(xml_records: dict[str, dict], db_docs: dict[str, dict]) -> list[dict]`
  - Each change dict: `{ "pcmNo": str, "type": "added" | "updated" | "missing" | "restored" | "unchanged", "before": dict | None, "after": dict | None }`
  - `official_snapshot(doc: dict) -> dict`

- [ ] **Step 1: Write the failing test**

Create `scripts/tests/test_official_sync.py`:

```python
from official_sync import classify_changes
from official_xml import content_hash


def record(pcm_no: str, zh_name: str) -> dict:
    return {
        "pcmNo": pcm_no,
        "firstIssueDate": "2008-03-31",
        "name": {"zh": zh_name, "en": "NAME", "sc": zh_name, "source": "official"},
        "trademark": {"zh": "牌", "en": "BRAND", "sc": "牌", "source": "official"},
        "dosageForm": {"zh": "糖漿劑", "en": "syrup", "sc": "糖浆剂", "source": "official"},
        "ingredients": {"zh": "地黃", "en": None, "sc": "地黄", "source": "official"},
        "regHolder": {"zh": "公司", "en": "COMPANY", "sc": "公司", "source": "official"},
        "packings": [
            {
                "id": "01",
                "description": {"zh": "每盒1瓶", "en": "1 bottle", "sc": "每盒1瓶", "source": "official"},
            }
        ],
    }


def db_doc(xml_record: dict, status: str = "active") -> dict:
    return {
        "pcmNo": xml_record["pcmNo"],
        "firstIssueDate": xml_record["firstIssueDate"],
        "display": {
            "name": xml_record["name"],
            "trademark": xml_record["trademark"],
            "dosageForm": xml_record["dosageForm"],
            "ingredients": xml_record["ingredients"],
            "regHolder": xml_record["regHolder"],
            "packings": xml_record["packings"],
            "images": [{"url": "https://example.com/a.jpg", "source": "mannings"}],
        },
        "official": {
            "status": status,
            "contentHash": content_hash(xml_record),
        },
    }


def types_by_pcm(changes: list[dict]) -> dict[str, str]:
    return {item["pcmNo"]: item["type"] for item in changes}


def test_classify_added_updated_missing_restored_unchanged():
    current = record("HKC-00008", "養陰清肺糖漿")
    updated = record("HKC-00008", "新名稱")
    added = record("HKC-00010", "新產品")
    missing = record("HKC-00011", "舊產品")
    restored = record("HKC-00012", "恢復產品")

    xml_records = {
        "HKC-00008": updated,
        "HKC-00010": added,
        "HKC-00012": restored,
        "HKC-00013": record("HKC-00013", "不變"),
    }
    db_docs = {
        "HKC-00008": db_doc(current),
        "HKC-00011": db_doc(missing),
        "HKC-00012": db_doc(restored, status="missing"),
        "HKC-00013": db_doc(record("HKC-00013", "不變")),
    }

    result = types_by_pcm(classify_changes(xml_records, db_docs))
    assert result["HKC-00010"] == "added"
    assert result["HKC-00008"] == "updated"
    assert result["HKC-00011"] == "missing"
    assert result["HKC-00012"] == "restored"
    assert result["HKC-00013"] == "unchanged"
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_sync.py::test_classify_added_updated_missing_restored_unchanged -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'official_sync'`

- [ ] **Step 3: Write minimal implementation**

Create `scripts/official_sync.py`:

```python
from __future__ import annotations

from official_xml import content_hash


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
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_sync.py::test_classify_added_updated_missing_restored_unchanged -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```powershell
git add scripts/official_sync.py scripts/tests/test_official_sync.py
git commit -m "feat: classify official PCM sync changes"
```

---

### Task 4: Build Mongo updates that preserve supplementary fields

**Files:**
- Modify: `scripts/official_sync.py`
- Modify: `scripts/tests/test_official_sync.py`

**Interfaces:**
- Consumes: `classify_changes()` results, `on_insert_fields()` from `official_common.py`
- Produces:
  - `merge_packings_preserving_images(official_packings: list[dict], existing_packings: list[dict] | None) -> list[dict]`
  - `build_product_update(change: dict, now: str, existing_doc: dict | None = None) -> dict | None`
  - Return value is a Mongo update document with `$set` and optional `$setOnInsert`
  - `unchanged` returns an update that only sets `official.lastSeenAt` and `official.importedAt`
  - `missing` returns an update that sets `official.status` to `missing`
  - Packing updates keep any existing `packings[].images`

- [ ] **Step 1: Write the failing test**

Append to `scripts/tests/test_official_sync.py`:

```python
from official_sync import build_product_update


def test_update_does_not_touch_images():
    xml_record = record("HKC-00008", "新名稱")
    change = {
        "pcmNo": "HKC-00008",
        "type": "updated",
        "before": None,
        "after": xml_record,
    }
    existing = {
        "display": {
            "packings": [
                {
                    "id": "01",
                    "description": xml_record["packings"][0]["description"],
                    "images": [{"url": "https://example.com/pack.jpg", "source": "hktv"}],
                }
            ]
        }
    }
    update = build_product_update(change, "2026-12-28T00:00:00+00:00", existing)
    set_fields = update["$set"]
    assert "display.images" not in set_fields
    assert "display.efficacy" not in set_fields
    assert set_fields["display.name"]["zh"] == "新名稱"
    assert set_fields["display.packings"][0]["images"][0]["url"] == "https://example.com/pack.jpg"
    assert set_fields["official.status"] == "active"
    assert set_fields["official.format"] == "xml"


def test_missing_update_only_changes_status():
    change = {
        "pcmNo": "HKC-00011",
        "type": "missing",
        "before": {"pcmNo": "HKC-00011"},
        "after": None,
    }
    update = build_product_update(change, "2026-12-28T00:00:00+00:00")
    assert update["$set"]["official.status"] == "missing"
    assert "display.name" not in update["$set"]
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_sync.py::test_update_does_not_touch_images tests/test_official_sync.py::test_missing_update_only_changes_status -v
```

Expected: FAIL with `ImportError: cannot import name 'build_product_update'`

- [ ] **Step 3: Write minimal implementation**

Add to `scripts/official_sync.py`:

```python
from official_common import on_insert_fields
from official_xml import content_hash


OFFICIAL_SOURCE = "Chinese Medicine Council of Hong Kong — list of proprietary Chinese medicines"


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
```

Keep the existing `content_hash` import at the top of the file; do not import it twice.

- [ ] **Step 4: Run test to verify it passes**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_sync.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```powershell
git add scripts/official_sync.py scripts/tests/test_official_sync.py
git commit -m "feat: build official sync updates without touching supplementary fields"
```

---

### Task 5: Download XML and delete files older than 30 days

**Files:**
- Create: `scripts/official_files.py`
- Create: `scripts/tests/test_official_files.py`

**Interfaces:**
- Consumes: none
- Produces:
  - `EN_URL = "https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_en.xml"`
  - `TC_URL = "https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_tc.xml"`
  - `save_download(directory: Path, filename: str, data: bytes) -> Path`
  - `download_official_xml(target_dir: Path, opener=...) -> tuple[Path, Path]`
  - `purge_old_downloads(root: Path, today: date, keep_days: int = 30) -> list[Path]`

- [ ] **Step 1: Write the failing test**

Create `scripts/tests/test_official_files.py`:

```python
from datetime import date
from pathlib import Path

from official_files import purge_old_downloads, save_download


def test_purge_deletes_only_files_older_than_30_days(tmp_path: Path):
    old_dir = tmp_path / "2026-11-01"
    keep_dir = tmp_path / "2026-12-10"
    old_dir.mkdir()
    keep_dir.mkdir()
    old_xml = save_download(old_dir, "list_of_pcm_en.xml", b"<xml />")
    keep_csv = save_download(keep_dir, "search-results-download_en.csv", b"a,b")

    deleted = purge_old_downloads(tmp_path, today=date(2026, 12, 28), keep_days=30)

    assert old_xml in deleted
    assert not old_xml.exists()
    assert keep_csv.exists()
    assert not old_dir.exists()
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_files.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'official_files'`

- [ ] **Step 3: Write minimal implementation**

Create `scripts/official_files.py`:

```python
from __future__ import annotations

import urllib.request
from datetime import date, datetime
from pathlib import Path

EN_URL = "https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_en.xml"
TC_URL = "https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_tc.xml"


def save_download(directory: Path, filename: str, data: bytes) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    path.write_bytes(data)
    return path


def download_official_xml(target_dir: Path, opener=urllib.request.urlopen) -> tuple[Path, Path]:
    en_bytes = opener(EN_URL, timeout=60).read()
    tc_bytes = opener(TC_URL, timeout=60).read()
    if not en_bytes or not tc_bytes:
        raise ValueError("Official XML download returned empty content")
    en_path = save_download(target_dir, "list_of_pcm_en.xml", en_bytes)
    tc_path = save_download(target_dir, "list_of_pcm_tc.xml", tc_bytes)
    return en_path, tc_path


def purge_old_downloads(root: Path, today: date, keep_days: int = 30) -> list[Path]:
    deleted: list[Path] = []
    if not root.exists():
        return deleted

    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        try:
            folder_date = datetime.strptime(child.name, "%Y-%m-%d").date()
        except ValueError:
            continue
        age = (today - folder_date).days
        if age <= keep_days:
            continue
        for path in child.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".xml", ".csv"}:
                path.unlink()
                deleted.append(path)
        if child.exists() and not any(child.iterdir()):
            child.rmdir()
    return deleted
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_files.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```powershell
git add scripts/official_files.py scripts/tests/test_official_files.py
git commit -m "feat: download official XML and purge files older than 30 days"
```

---

### Task 6: Apply a sync run with abort-on-invalid-input

**Files:**
- Modify: `scripts/official_sync.py`
- Modify: `scripts/tests/test_official_sync.py`
- Create: `scripts/sync_official_xml.py`

**Interfaces:**
- Consumes: Tasks 2-5
- Produces:
  - `load_db_docs(col) -> dict[str, dict]`
  - `apply_changes(col, audit_col, changes: list[dict], now: str) -> dict[str, int]`
  - `run_sync(en_path: Path, tc_path: Path, col, audit_col, now: str) -> dict[str, int]`
  - CLI: `python sync_official_xml.py` downloads live XML; `--en` and `--tc` use local files
  - Counts keys: `added`, `updated`, `missing`, `restored`, `unchanged`

- [ ] **Step 1: Write the failing test**

Append to `scripts/tests/test_official_sync.py`:

```python
from pathlib import Path

from official_sync import run_sync

FIXTURES = Path(__file__).parent / "fixtures"


class FakeResult:
    def __init__(self):
        self.upserted_count = 0
        self.modified_count = 0
        self.matched_count = 0


class FakeCollection:
    def __init__(self, docs=None):
        self.docs = {doc["pcmNo"]: doc for doc in (docs or [])}

    def find(self, *_args, **_kwargs):
        return list(self.docs.values())

    def bulk_write(self, ops, ordered=False):
        result = FakeResult()
        for op in ops:
            pcm_no = op._filter["pcmNo"]
            existing = self.docs.get(pcm_no)
            update = op._doc
            if existing is None:
                doc = {"pcmNo": pcm_no, "display": {}}
                self.docs[pcm_no] = doc
                existing = doc
                result.upserted_count += 1
            else:
                result.matched_count += 1
                result.modified_count += 1
            for key, value in update.get("$set", {}).items():
                target = existing
                parts = key.split(".")
                for part in parts[:-1]:
                    target = target.setdefault(part, {})
                target[parts[-1]] = value
            for key, value in update.get("$setOnInsert", {}).items():
                target = existing
                parts = key.split(".")
                for part in parts[:-1]:
                    target = target.setdefault(part, {})
                target.setdefault(parts[-1], value)
        return result

    def insert_many(self, rows):
        self.docs.update({f"audit-{index}": row for index, row in enumerate(rows)})


def test_run_sync_adds_fixture_records_and_keeps_images():
    existing = {
        "pcmNo": "HKC-00008",
        "display": {
            "name": {"zh": "舊名", "en": "OLD", "sc": "旧名", "source": "official"},
            "images": [{"url": "https://example.com/a.jpg", "source": "mannings"}],
        },
        "official": {"status": "active", "contentHash": "old"},
    }
    col = FakeCollection([existing])
    audit = FakeCollection()
    counts = run_sync(
        FIXTURES / "list_of_pcm_en.xml",
        FIXTURES / "list_of_pcm_tc.xml",
        col,
        audit,
        "2026-12-28T00:00:00+00:00",
    )
    assert counts["added"] == 1
    assert counts["updated"] == 1
    assert col.docs["HKC-00008"]["display"]["images"][0]["url"] == "https://example.com/a.jpg"
    assert col.docs["HKC-00008"]["display"]["name"]["zh"] == "養陰清肺糖漿"
    assert col.docs["HKC-00009"]["official"]["status"] == "active"


def test_run_sync_aborts_when_xml_ids_mismatch(tmp_path: Path):
    bad_tc = tmp_path / "bad_tc.xml"
    bad_tc.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<cmdListOfProprietaryChineseMedicine>
  <contents></contents>
</cmdListOfProprietaryChineseMedicine>
""",
        encoding="utf-8",
    )
    col = FakeCollection()
    try:
        run_sync(
            FIXTURES / "list_of_pcm_en.xml",
            bad_tc,
            col,
            FakeCollection(),
            "2026-12-28T00:00:00+00:00",
        )
        raise AssertionError("expected ValueError")
    except ValueError:
        assert col.docs == {}
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_sync.py::test_run_sync_adds_fixture_records_and_keeps_images tests/test_official_sync.py::test_run_sync_aborts_when_xml_ids_mismatch -v
```

Expected: FAIL with `ImportError: cannot import name 'run_sync'`

- [ ] **Step 3: Write minimal implementation**

Add to `scripts/official_sync.py`:

```python
from pathlib import Path

from pymongo import UpdateOne

from official_xml import merge_official_records, parse_pcm_xml


def load_db_docs(col) -> dict[str, dict]:
    return {doc["pcmNo"]: doc for doc in col.find({}, {"display.images": 1, "display": 1, "pcmNo": 1, "firstIssueDate": 1, "official": 1})}


def apply_changes(col, audit_col, changes: list[dict], now: str, db_docs: dict[str, dict] | None = None) -> dict[str, int]:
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
    if ops:
        col.bulk_write(ops, ordered=False)
    if audit_rows:
        audit_col.insert_many(audit_rows)
    return counts


def run_sync(en_path: Path, tc_path: Path, col, audit_col, now: str) -> dict[str, int]:
    xml_records = merge_official_records(parse_pcm_xml(en_path), parse_pcm_xml(tc_path))
    db_docs = load_db_docs(col)
    changes = classify_changes(xml_records, db_docs)
    return apply_changes(col, audit_col, changes, now, db_docs)
```

Create `scripts/sync_official_xml.py`:

```python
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
        log_path.write_text(log_path.read_text(encoding="utf-8") + line + "\n" if log_path.exists() else line + "\n", encoding="utf-8")
    except Exception as exc:
        line = f"{started.isoformat()} error {exc}"
        print(line)
        log_path.write_text(log_path.read_text(encoding="utf-8") + line + "\n" if log_path.exists() else line + "\n", encoding="utf-8")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
```

If download or XML validation fails, `run_sync` is never called, so the database stays unchanged.

- [ ] **Step 4: Run test to verify it passes**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests/test_official_sync.py tests/test_official_xml.py tests/test_official_files.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```powershell
git add scripts/official_sync.py scripts/sync_official_xml.py scripts/tests/test_official_sync.py
git commit -m "feat: apply official XML sync and write audit records"
```

---

### Task 7: Return official.status from the product API

**Files:**
- Modify: `backend/src/mapProduct.js`
- Test: manual API check after backend restart

**Interfaces:**
- Consumes: `doc.official.status`
- Produces: JSON field `officialStatus` on list and detail responses

- [ ] **Step 1: Write the failing check**

The backend has no JS test runner. Use a one-off Node assertion after the code change. First confirm the current mapper does not return the field:

```powershell
cd C:\Users\yz\Desktop\FYP\backend
node --input-type=module -e "import { mapProduct } from './src/mapProduct.js'; const mapped = mapProduct({ pcmNo: 'HKC-00008', official: { status: 'missing' }, display: {} }); if (mapped.officialStatus !== 'missing') { console.error('missing officialStatus'); process.exit(1); }"
```

Expected: FAIL / exit code 1 with `missing officialStatus`

- [ ] **Step 2: Write minimal implementation**

In `backend/src/mapProduct.js`, add this property to the returned object, immediately after `pcmNo`:

```javascript
    pcmNo: doc.pcmNo,
    officialStatus: doc.official?.status ?? null,
    firstIssueDate: doc.firstIssueDate ?? null,
```

- [ ] **Step 3: Run the check again**

```powershell
cd C:\Users\yz\Desktop\FYP\backend
node --input-type=module -e "import { mapProduct } from './src/mapProduct.js'; const mapped = mapProduct({ pcmNo: 'HKC-00008', official: { status: 'missing' }, display: {} }); if (mapped.officialStatus !== 'missing') { console.error('missing officialStatus'); process.exit(1); } console.log('ok');"
```

Expected: `ok`

- [ ] **Step 4: Commit**

```powershell
git add backend/src/mapProduct.js
git commit -m "feat: expose official registration status in product API"
```

---

### Task 8: Backup script, docs, and Windows daily schedule

**Files:**
- Create: `scripts/backup_cpm.py`
- Modify: `docs/DATA_MODEL.md`
- Modify: `docs/AZURE_COSMOS_SETUP.md`
- Modify: `README.md`

**Interfaces:**
- Consumes: `.env` Cosmos connection
- Produces: `data/backups/cpm_products-YYYYMMDD-HHMMSS.json`; documented daily command

- [ ] **Step 1: Write backup script**

Create `scripts/backup_cpm.py`:

```python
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
```

- [ ] **Step 2: Update docs**

In `docs/DATA_MODEL.md`, add:

```markdown
## 官方同步狀態

| 欄位 | 用途 |
|------|------|
| `official.status` | `active` 仍在最新官方名單；`missing` 已不在最新官方名單 |
| `official.lastSeenAt` | 最近一次在官方 XML 出現的時間 |
| `official.contentHash` | 官方欄位指紋 |
| `official.importedAt` | 最近一次成功同步時間 |
| `official.format` | 日常同步寫入 `xml` |

變更紀錄寫入集合 `pcm_official_changes`。官方日常來源改為英文和繁體 XML。簡體官方欄位由繁體轉成簡體。
```

In `docs/AZURE_COSMOS_SETUP.md`, replace section 4 with:

```markdown
## 4. 同步官方 XML

先備份，再同步：

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
pip install -r requirements.txt
python backup_cpm.py
python sync_official_xml.py
```

每日排程可在「工作排程器」建立基本工作，每天執行：

```powershell
python C:\Users\yz\Desktop\FYP\scripts\sync_official_xml.py
```

下載檔存在 `data/official/YYYY-MM-DD/`，超過 30 天會自動刪除。CSV 匯入仍可作後備。
```

In `README.md`, add:

```markdown
4. Official daily sync: `cd scripts` → `python backup_cpm.py` → `python sync_official_xml.py`.
```

- [ ] **Step 3: Run unit tests, then backup**

```powershell
cd C:\Users\yz\Desktop\FYP\scripts
python -m pytest tests -v
python backup_cpm.py
```

Expected: all tests PASS; backup prints a document count and a path under `data/backups/`.

Do not run the live `sync_official_xml.py` until the user confirms the backup file exists.

- [ ] **Step 4: Commit**

```powershell
git add scripts/backup_cpm.py docs/DATA_MODEL.md docs/AZURE_COSMOS_SETUP.md README.md
git commit -m "docs: add official XML sync backup and schedule instructions"
```

---

## Spec coverage

- Official XML daily source: Tasks 5 and 6
- EN + TC only, SC converted from TC: Task 2
- Auto-apply official changes with audit: Tasks 4 and 6
- Missing records kept and flagged: Tasks 3 and 4
- 30-day XML/CSV retention under `data/official/`: Task 5
- Abort on download/parse/count mismatch: Task 6
- Cosmos 429 retry: Task 6
- Do not overwrite supplementary fields, including packing images: Task 4
- API returns `official.status`: Task 7
- Backup before first live sync: Task 8
- Windows schedule, no Azure deploy: Task 8
- Frontend display of missing status: out of scope
