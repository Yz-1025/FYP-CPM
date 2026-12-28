import json
from collections import Counter, defaultdict
from pathlib import Path

inv = json.loads(Path(r"C:\Users\yz\Desktop\FYP\data\brand_inventory.json").read_text(encoding="utf-8"))
out_dir = Path(r"C:\Users\yz\Desktop\FYP\data\brand_results")
out_dir.mkdir(parents=True, exist_ok=True)

holders = inv["holders"]
holder_lines = []
for i, h in enumerate(holders, start=1):
    brands = ", ".join(h.get("brands", [])[:8])
    samples = ", ".join(h.get("samples", [])[:3]) if isinstance(h.get("samples", [None])[0] if h.get("samples") else None, str) else ""
    if h.get("samples") and isinstance(h["samples"][0], dict):
        samples = ", ".join(s.get("name", "") for s in h["samples"][:3])
    holder_lines.append(f"{i}\t{h['count']}\t{h['holder']}\t{brands}\t{samples}")
(out_dir / "_all_holders.txt").write_text("\n".join(holder_lines), encoding="utf-8")

small = [b for b in inv["brands"] if b["count"] < 5 and b["brand"] != "(無商標)"]
# group small brands by primary holder
by_holder = defaultdict(list)
for b in small:
    primary = b["holders"][0][0] if b["holders"] else "(無持有人)"
    by_holder[primary].append(b)

small_lines = [f"small_brands={len(small)} holders_with_small={len(by_holder)}"]
for holder, brands in sorted(by_holder.items(), key=lambda kv: -sum(x["count"] for x in kv[1])):
    total = sum(x["count"] for x in brands)
    names = "; ".join(f"{x['brand']}({x['count']})" for x in brands[:20])
    extra = "" if len(brands) <= 20 else f" ... +{len(brands)-20}"
    small_lines.append(f"{total}\t{len(brands)}\t{holder}\t{names}{extra}")
(out_dir / "_small_by_holder.txt").write_text("\n".join(small_lines), encoding="utf-8")

print("holders", len(holders))
print("small", len(small))
print("small holders", len(by_holder))
print("small count>=2", sum(1 for b in small if b["count"] >= 2))
print("small count==1", sum(1 for b in small if b["count"] == 1))
