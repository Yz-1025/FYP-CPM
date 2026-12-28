import json
from collections import defaultdict
from pathlib import Path

p = Path(r"C:\Users\yz\Desktop\FYP\data\brand_inventory.json")
data = json.loads(p.read_text(encoding="utf-8"))
holders = data["holders"][322:365]
wanted = {h["holder"] for h in holders}

# also missing samples from 201-365
missing_idx = [226, 233, 242, 243, 245, 322, 323, 325, 327, 328, 330, 333, 335, 343, 346, 355, 358, 363]
missing_names = {data["holders"][i-1]["holder"] for i in missing_idx}

by_holder = defaultdict(list)
for b in data["brands"]:
    brand = b.get("brand")
    for hh, c in b.get("holders", []):
        if hh in wanted or hh in missing_names:
            by_holder[hh].append({"brand": brand, "count": c, "samples": []})
    for s in b.get("samples", []):
        h = s.get("holder")
        if h in wanted or h in missing_names:
            by_holder[h].append({"sample": s.get("name"), "pcmNo": s.get("pcmNo"), "brand": b.get("brand")})

# also scan all keys for product lists
print("BRAND KEYS", list(data["brands"][0].keys()) if data["brands"] else None)
print("HOLDER KEYS", list(data["holders"][0].keys()) if data["holders"] else None)

out = []
for i, h in enumerate(data["holders"][200:365], 201):
    name = h["holder"]
    if name not in wanted and name not in missing_names:
        continue
    recs = by_holder.get(name, [])
    print(f"\n=== {i} {name} count={h['count']} ===")
    print(json.dumps(recs, ensure_ascii=False)[:2000])

# dump holder objects for missing
print("\n\nHOLDER OBJECTS MISSING:")
for i in missing_idx:
    print(i, json.dumps(data["holders"][i-1], ensure_ascii=False)[:1500])
