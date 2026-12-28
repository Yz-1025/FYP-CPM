import json
from collections import defaultdict
from pathlib import Path

p = Path(r"C:\Users\yz\Desktop\FYP\data\brand_inventory.json")
data = json.loads(p.read_text(encoding="utf-8"))
holders = {h["holder"] for h in data["holders"][200:365]}
found = defaultdict(list)
for b in data["brands"]:
    for s in b.get("samples", []):
        h = s.get("holder")
        if h in holders:
            found[h].append((s.get("pcmNo"), s.get("name"), b.get("brand")))
    for hh, c in b.get("holders", []):
        if hh in holders and hh not in found:
            found[hh]  # touch

missing = []
for i, h in enumerate(data["holders"][200:365], 201):
    name = h["holder"]
    recs = found.get(name, [])
    if not recs:
        missing.append((i, name, h["count"]))
        print(f"MISSING {i}|{h['count']}|{name}")
    else:
        print(f"OK {i}|{name}|{recs[:3]}")

print("MISSING COUNT", len(missing))
