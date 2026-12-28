# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
master = json.loads((ROOT / "data" / "brand_results" / "master_classification.json").read_text(encoding="utf-8"))
inv = json.loads((ROOT / "data" / "brand_inventory.json").read_text(encoding="utf-8"))

brand_by_holder = {}
samples_by_holder = {}
for b in inv["brands"]:
    for holder, count in b.get("holders") or []:
        brand_by_holder.setdefault(holder, []).append((b["brand"], count))
    for s in b.get("samples") or []:
        holder = s.get("holder")
        if holder:
            samples_by_holder.setdefault(holder, []).append({
                "pcmNo": s.get("pcmNo"),
                "name": s.get("name"),
                "brand": b["brand"],
            })

rows = []
for h in master["holders"]:
    if "本輪未找到可核對的官方產品網站" in (h.get("evidence") or ""):
        brands = sorted(brand_by_holder.get(h["holder"], []), key=lambda x: -x[1])
        samples = samples_by_holder.get(h["holder"], [])[:5]
        rows.append({
            "holder": h["holder"],
            "count": h["count"],
            "brands": [f"{name}({c})" for name, c in brands[:10]],
            "samples": samples,
        })

rows.sort(key=lambda r: -r["count"])
out = ROOT / "data" / "brand_results" / "_unsearched_holders.json"
out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print("unsearched", len(rows), "products", sum(r["count"] for r in rows))
print("with samples", sum(1 for r in rows if r["samples"]))
print("with brands", sum(1 for r in rows if r["brands"]))
