import json
from collections import defaultdict
from pathlib import Path

p = Path(r"C:\Users\yz\Desktop\FYP\data\brand_inventory.json")
data = json.loads(p.read_text(encoding="utf-8"))
holders = data["holders"][:80]
samples = defaultdict(list)
brands = defaultdict(list)
for b in data["brands"]:
    brand = b.get("brand")
    for h, c in b.get("holders", []):
        if len(brands[h]) < 4:
            brands[h].append(f"{brand}({c})")
    for s in b.get("samples", []):
        h = s.get("holder")
        if h and len(samples[h]) < 3:
            samples[h].append(s.get("name"))

out = []
for i, h in enumerate(holders, 1):
    name = h["holder"]
    rec = {
        "i": i,
        "holder": name,
        "count": h["count"],
        "samples": samples.get(name, []),
        "brands": brands.get(name, []),
    }
    out.append(rec)
    print(f"{i:02d}|{h['count']}|{name}|{'; '.join(brands.get(name, []))}|{'; '.join(samples.get(name, []))}")

Path(r"C:\Users\yz\Desktop\FYP\data\brand_results\_top80_meta.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("TOTAL", len(out))
