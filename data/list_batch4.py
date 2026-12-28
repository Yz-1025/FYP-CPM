# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = json.loads(Path(r"C:\Users\yz\Desktop\FYP\data\brand_results\_unsearched_batch_4.json").read_text(encoding="utf-8"))
print("count", len(rows))
for i, r in enumerate(rows, 1):
    brands = "; ".join(r.get("brands") or [])
    names = "; ".join(r.get("all_names") or [])
    print(f"{i}\t{r['count']}\t{r['holder']}\t{brands}\t{names}")
