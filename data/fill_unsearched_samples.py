# -*- coding: utf-8 -*-
"""Read-only: fill product samples for unsearched holders."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
load_dotenv(ROOT / ".env")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")
DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")

rows = json.loads((ROOT / "data" / "brand_results" / "_unsearched_holders.json").read_text(encoding="utf-8"))
holders = [r["holder"] for r in rows]

if not URI:
    raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

client = MongoClient(URI, tls=True)
col = client[DB_NAME][COLLECTION]
docs = list(col.find(
    {"display.regHolder.zh": {"$in": holders}},
    {
        "pcmNo": 1,
        "display.name.zh": 1,
        "display.trademark.zh": 1,
        "display.regHolder.zh": 1,
        "_id": 0,
    },
))
client.close()

by_holder = {}
for d in docs:
    holder = ((d.get("display") or {}).get("regHolder") or {}).get("zh") or ""
    name = ((d.get("display") or {}).get("name") or {}).get("zh")
    brand = ((d.get("display") or {}).get("trademark") or {}).get("zh") or "(無商標)"
    by_holder.setdefault(holder, []).append({
        "pcmNo": d.get("pcmNo"),
        "name": name,
        "brand": brand,
    })

for r in rows:
    products = by_holder.get(r["holder"], [])
    r["db_count"] = len(products)
    if not r.get("samples"):
        r["samples"] = products[:5]
    r["all_names"] = [p.get("name") for p in products[:8]]
    if not r.get("brands"):
        brands = {}
        for p in products:
            brands[p["brand"]] = brands.get(p["brand"], 0) + 1
        r["brands"] = [f"{k}({v})" for k, v in sorted(brands.items(), key=lambda kv: -kv[1])]

out = ROOT / "data" / "brand_results" / "_unsearched_holders.json"
out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print("holders", len(rows), "docs", len(docs))
print("still no samples", sum(1 for r in rows if not r.get("samples")))
print("count mismatch", sum(1 for r in rows if r.get("db_count") != r.get("count")))
for r in rows[:8]:
    print(r["holder"], r["count"], r.get("db_count"), r.get("all_names"))
