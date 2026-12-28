# -*- coding: utf-8 -*-
"""Export 可用 brands, holders, and no-trademark rows from master_classification."""
import json
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
RESULT = ROOT / "data" / "brand_results"
master = json.loads((RESULT / "master_classification.json").read_text(encoding="utf-8"))

usable_brands = [r for r in master["brands"] if r["status"] == "可用"]
usable_brands.sort(key=lambda r: (-r["count"], r["brand"]))

usable_holders = [r for r in master["holders"] if r["status"] == "可用"]
usable_holders.sort(key=lambda r: (-r["count"], r["holder"]))

no_tm_usable = [r for r in master["no_trademark"]["holders"] if r["status"] == "可用"]
no_tm_usable.sort(key=lambda r: (-r["count"], r["holder"]))

out_json = {
    "generated_from": "master_classification.json",
    "note": "本輪暫停長尾抽樣；可用僅表示官方產品頁可對照，非全庫 HKC 核實。",
    "counts": {
        "usable_brands": len(usable_brands),
        "usable_brand_products": sum(r["count"] for r in usable_brands),
        "usable_holders": len(usable_holders),
        "usable_holder_products": sum(r["count"] for r in usable_holders),
        "no_trademark_usable_holders": len(no_tm_usable),
        "no_trademark_usable_products": sum(r["count"] for r in no_tm_usable),
    },
    "brands": [
        {
            "brand": r["brand"],
            "count": r["count"],
            "url": r.get("url") or "",
            "source": r.get("source"),
            "holders": r.get("holders"),
        }
        for r in usable_brands
    ],
    "holders": [
        {
            "holder": r["holder"],
            "count": r["count"],
            "url": r.get("url") or "",
            "evidence": r.get("evidence") or "",
        }
        for r in usable_holders
    ],
    "no_trademark_by_usable_holder": no_tm_usable,
}

(RESULT / "usable_sources.json").write_text(
    json.dumps(out_json, ensure_ascii=False, indent=2), encoding="utf-8"
)

lines = []
lines.append("# 可用官方來源清單（Phase 3）")
lines.append("")
lines.append("日期：2026-12-29")
lines.append("")
lines.append("長尾逐商標抽樣已暫停；以下為目前合併名單中標為 **可用** 的項目。")
lines.append("")
lines.append("## 數量")
lines.append("")
c = out_json["counts"]
lines.append(f"- 可用品牌：**{c['usable_brands']}** 個（涵蓋 **{c['usable_brand_products']}** 條有商標產品）")
lines.append(f"- 可用持有人：**{c['usable_holders']}** 個（涵蓋 **{c['usable_holder_products']}** 條有商標產品）")
lines.append(f"- 無商標產品落在「持有人可用」：**{c['no_trademark_usable_products']}** 條（**{c['no_trademark_usable_holders']}** 個持有人）")
lines.append("")
lines.append("## 可用品牌")
lines.append("")
lines.append("| 品牌 | 產品數 | 來源 | 官方網址 |")
lines.append("|------|--------|------|----------|")
for r in usable_brands:
    url = r.get("url") or "—"
    src = r.get("source") or "—"
    lines.append(f"| {r['brand']} | {r['count']} | {src} | {url} |")
lines.append("")
lines.append("## 可用持有人")
lines.append("")
lines.append("| 持有人 | 產品數 | 官方網址 |")
lines.append("|--------|--------|----------|")
for r in usable_holders:
    url = r.get("url") or "—"
    lines.append(f"| {r['holder']} | {r['count']} | {url} |")
lines.append("")
lines.append("## 無商標（持有人官網可用）")
lines.append("")
lines.append("| 持有人 | 無商標產品數 | 官網 |")
lines.append("|--------|--------------|------|")
for r in no_tm_usable:
    url = r.get("url") or "—"
    lines.append(f"| {r['holder']} | {r['count']} | {url} |")
lines.append("")
lines.append("完整三類名單見 `2026-12-29-phase3-brand-master-list.md`；機器可讀檔：`data/brand_results/usable_sources.json`。")
lines.append("")

md_path = ROOT / "docs" / "superpowers" / "specs" / "2026-12-29-phase3-usable-only.md"
md_path.write_text("\n".join(lines), encoding="utf-8")
print(md_path)
print("usable brands", len(usable_brands), "holders", len(usable_holders))