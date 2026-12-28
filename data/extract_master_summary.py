# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
data = json.loads((ROOT / "data" / "brand_results" / "master_classification.json").read_text(encoding="utf-8"))

print("=== USABLE BRANDS ===")
for r in sorted([b for b in data["brands"] if b["status"] == "可用"], key=lambda x: (-x["count"], x["brand"])):
    print(f"{r['count']}\t{r['brand']}\t{r.get('url') or ''}")

print("\n=== USABLE HOLDERS ===")
for r in sorted([h for h in data["holders"] if h["status"] == "可用"], key=lambda x: (-x["count"], x["holder"])):
    print(f"{r['count']}\t{r['holder']}\t{r.get('url') or ''}")

print("\n=== NO TRADEMARK ===")
for r in data["no_trademark"]["holders"]:
    print(f"{r['count']}\t{r['status']}\t{r['holder']}\t{r.get('url') or ''}")

print("\n=== REVIEW HOLDERS ===")
for r in sorted([h for h in data["holders"] if h["status"] == "需要人工審查"], key=lambda x: (-x["count"], x["holder"])):
    print(f"{r['count']}\t{r['holder']}\t{r.get('url') or ''}")

print("\n=== UNUSABLE HOLDERS ===")
for r in sorted([h for h in data["holders"] if h["status"] == "不可用"], key=lambda x: (-x["count"], x["holder"])):
    print(f"{r['count']}\t{r['holder']}")

print("\ncounts brands", dict(Counter(b["status"] for b in data["brands"])))
print("counts holders", dict(Counter(h["status"] for h in data["holders"])))
