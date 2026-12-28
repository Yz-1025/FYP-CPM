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
