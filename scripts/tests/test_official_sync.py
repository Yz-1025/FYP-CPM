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


def test_unchanged_update_only_sets_last_seen():
    change = {
        "pcmNo": "HKC-00013",
        "type": "unchanged",
        "before": {"pcmNo": "HKC-00013"},
        "after": record("HKC-00013", "不變"),
    }
    update = build_product_update(change, "2026-12-28T00:00:00+00:00")
    assert update == {"$set": {"official.lastSeenAt": "2026-12-28T00:00:00+00:00"}}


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

