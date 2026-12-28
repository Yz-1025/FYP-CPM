# -*- coding: utf-8 -*-
"""Build long-tail brand audit batches (count < 5, not yet individually audited)."""
import json
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
INV = json.loads((ROOT / "data" / "brand_inventory.json").read_text(encoding="utf-8"))
MASTER = json.loads((ROOT / "data" / "brand_results" / "master_classification.json").read_text(encoding="utf-8"))

audited = {b["brand"] for b in MASTER["brands"] if b.get("source") == "audited"}
extra = {b["brand"] for b in MASTER["brands"] if b.get("source") == "extra"}
usable_holders = {h["holder"] for h in MASTER["holders"] if h["status"] == "可用"}

queue = []
for row in INV["brands"]:
    brand = row["brand"]
    if brand == "(無商標)":
        continue
    if row["count"] >= 5:
        continue
    if brand in audited or brand in extra:
        continue
    holders = row.get("holders") or []
    primary = holders[0][0] if holders else ""
    if primary not in usable_holders:
        continue
    samples = row.get("samples") or []
    queue.append({
        "brand": brand,
        "count": row["count"],
        "holders": holders,
        "samples": samples[:3],
        "primary_holder": primary,
        "holder_url": next((h["url"] for h in MASTER["holders"] if h["holder"] == primary), ""),
    })

queue.sort(key=lambda r: (-r["count"], r["brand"]))
OUT_DIR = ROOT / "data" / "brand_results"
BATCH_SIZE = 40
for i in range(0, len(queue), BATCH_SIZE):
    chunk = queue[i : i + BATCH_SIZE]
    n = i // BATCH_SIZE + 1
    out = OUT_DIR / f"_longtail_batch_{n}.json"
    out.write_text(json.dumps(chunk, ensure_ascii=False, indent=2), encoding="utf-8")
    print(n, len(chunk), out.name)

print("total queued", len(queue), "products", sum(r["count"] for r in queue))