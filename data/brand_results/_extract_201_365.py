import json
from collections import defaultdict
from pathlib import Path

p = Path(r"C:\Users\yz\Desktop\FYP\data\brand_inventory.json")
data = json.loads(p.read_text(encoding="utf-8"))
holders = data["holders"][200:365]
samples = defaultdict(list)
brands = defaultdict(list)
pcm = defaultdict(list)
for b in data["brands"]:
    brand = b.get("brand")
    for h, c in b.get("holders", []):
        brands[h].append((c, brand))
    for s in b.get("samples", []):
        h = s.get("holder")
        if h and len(samples[h]) < 5:
            samples[h].append(s.get("name"))
            pcm[h].append(s.get("pcmNo"))

out = []
lines = []
for i, h in enumerate(holders, 201):
    name = h["holder"]
    brand_list = [f"{brand}({c})" for c, brand in sorted(brands.get(name, []), reverse=True)[:8]]
    rec = {
        "i": i,
        "holder": name,
        "count": h["count"],
        "samples": samples.get(name, []),
        "pcmNos": pcm.get(name, []),
        "brands": brand_list,
    }
    out.append(rec)
    lines.append(
        f"{i}|{h['count']}|{name}|{'; '.join(brand_list)}|{'; '.join(samples.get(name, []))}|{'; '.join(pcm.get(name, []))}"
    )

Path(r"C:\Users\yz\Desktop\FYP\data\brand_results\_holders_201_365_meta.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
)
Path(r"C:\Users\yz\Desktop\FYP\data\brand_results\_holders_201_365_meta.txt").write_text(
    "\n".join(lines) + f"\nTOTAL {len(out)}\n", encoding="utf-8"
)
print("TOTAL", len(out))
print("missing samples", sum(1 for r in out if not r["samples"]))
