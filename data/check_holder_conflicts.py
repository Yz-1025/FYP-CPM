# -*- coding: utf-8 -*-
import json
from pathlib import Path

RESULT = Path(r"C:\Users\yz\Desktop\FYP\data\brand_results")
files = [
    RESULT / "holder_audit_manual.json",
    RESULT / "holder_audit_manual_2.json",
    *sorted(RESULT.glob("holder_audit_unsearched_*.json")),
]
seen = {}
for path in files:
    rows = json.loads(path.read_text(encoding="utf-8"))
    for row in rows:
        holder = row["holder"]
        prev = seen.get(holder)
        if prev and prev[1] != row["status"]:
            print(f"CONFLICT {holder}: {prev[0]}={prev[1]} -> {path.name}={row['status']}")
        seen[holder] = (path.name, row["status"], row.get("url") or "")

master = json.loads((RESULT / "master_classification.json").read_text(encoding="utf-8"))
print("\nusable holders whose brand inheritance may matter")
for h in master["holders"]:
    if h["holder"] in {"保滋堂潘務菴", "新興制葯廠", "香港南山藥廠有限公司", "華順藥業有限公司"}:
        print(h["holder"], h["status"], h.get("url"))
