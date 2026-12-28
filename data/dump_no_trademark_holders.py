# -*- coding: utf-8 -*-
"""Read-only: list every holder of unbranded pCm products."""
import json
import os
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
load_dotenv(ROOT / ".env")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")
DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")

if not URI:
    raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

client = MongoClient(URI, tls=True)
col = client[DB_NAME][COLLECTION]
docs = list(col.find(
    {},
    {
        "pcmNo": 1,
        "display.name.zh": 1,
        "display.trademark.zh": 1,
        "display.regHolder.zh": 1,
        "_id": 0,
    },
))
client.close()

counts = Counter()
samples = {}
for d in docs:
    brand = ((d.get("display") or {}).get("trademark") or {}).get("zh") or ""
    if brand.strip():
        continue
    holder = ((d.get("display") or {}).get("regHolder") or {}).get("zh") or "(無持有人)"
    counts[holder] += 1
    samples.setdefault(holder, [])
    if len(samples[holder]) < 3:
        samples[holder].append({
            "pcmNo": d.get("pcmNo"),
            "name": ((d.get("display") or {}).get("name") or {}).get("zh"),
        })

rows = [
    {"holder": holder, "count": count, "samples": samples[holder]}
    for holder, count in counts.most_common()
]
out = ROOT / "data" / "brand_results" / "no_trademark_holders.json"
out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print("products", sum(counts.values()), "holders", len(rows))
print("wrote", out)
