# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
RESULT = ROOT / "data" / "brand_results"
unsearched = json.loads((RESULT / "_unsearched_holders.json").read_text(encoding="utf-8"))
wanted = {r["holder"] for r in unsearched}

found = {}
for path in [
    RESULT / "holder_audit_manual.json",
    RESULT / "holder_audit_manual_2.json",
    *sorted(RESULT.glob("holder_audit_unsearched_*.json")),
]:
    if not path.exists():
        continue
    rows = json.loads(path.read_text(encoding="utf-8"))
    print(path.name, len(rows))
    for row in rows:
        holder = row.get("holder")
        if holder:
            found[holder] = (path.name, row.get("status"), row.get("url") or "")

print("unsearched", len(wanted), "covered", len(wanted & set(found)), "missing", len(wanted - set(found)))
for holder in sorted(wanted - set(found)):
    print("MISSING", holder)

for i in range(1, 5):
    batch_path = RESULT / f"_unsearched_batch_{i}.json"
    if not batch_path.exists():
        continue
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    names = {r["holder"] for r in batch}
    print(f"batch {i}", len(names), "covered", len(names & set(found)), "missing", len(names - set(found)))
    for holder in sorted(names - set(found)):
        print("  missing", holder)
