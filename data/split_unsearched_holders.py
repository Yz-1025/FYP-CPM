# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
rows = json.loads((ROOT / "data" / "brand_results" / "_unsearched_holders.json").read_text(encoding="utf-8"))
n = 4
size = (len(rows) + n - 1) // n
for i in range(n):
    chunk = rows[i * size:(i + 1) * size]
    path = ROOT / "data" / "brand_results" / f"_unsearched_batch_{i+1}.json"
    path.write_text(json.dumps(chunk, ensure_ascii=False, indent=2), encoding="utf-8")
    print(path.name, len(chunk), "products", sum(r["count"] for r in chunk))
