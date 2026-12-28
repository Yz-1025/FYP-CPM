import json
from pathlib import Path

inv = json.loads(Path(r"C:\Users\yz\Desktop\FYP\data\brand_inventory.json").read_text(encoding="utf-8"))
holders = inv["holders"]
print("total", len(holders))
print("holders_ge_10", sum(1 for h in holders if h["count"] >= 10))
print("holders_5_9", sum(1 for h in holders if 5 <= h["count"] <= 9))
print("holders_lt_5", sum(1 for h in holders if h["count"] < 5))
print("--- remaining holders 81+ ---")
for i, h in enumerate(holders[80:], start=81):
    print(f"{i}\t{h['count']}\t{h['holder']}")
