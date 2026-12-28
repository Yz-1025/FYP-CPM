# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
inv = json.loads((ROOT / "data" / "brand_inventory.json").read_text(encoding="utf-8"))
master = json.loads((ROOT / "data" / "brand_results" / "master_classification.json").read_text(encoding="utf-8"))

inv_brands = [b for b in inv["brands"] if b["brand"] != "(無商標)"]
inv_holders = inv["holders"]
print("inventory brands", len(inv_brands), "holders", len(inv_holders), "products", inv.get("total") or inv.get("product_count"))
print("master brands", len(master["brands"]), "holders", len(master["holders"]))

inv_brand_set = {b["brand"] for b in inv_brands}
master_brand_set = {b["brand"] for b in master["brands"]}
print("missing brands", sorted(inv_brand_set - master_brand_set)[:20], "count", len(inv_brand_set - master_brand_set))
print("extra brands", sorted(master_brand_set - inv_brand_set)[:20], "count", len(master_brand_set - inv_brand_set))

inv_holder_set = {h["holder"] for h in inv_holders}
master_holder_set = {h["holder"] for h in master["holders"]}
print("missing holders", len(inv_holder_set - master_holder_set), "extra holders", len(master_holder_set - inv_holder_set))

bc = Counter(b["status"] for b in master["brands"])
hc = Counter(h["status"] for h in master["holders"])
print("brand status", dict(bc), "sum", sum(bc.values()))
print("holder status", dict(hc), "sum", sum(hc.values()))

src = Counter(b.get("source") for b in master["brands"])
print("brand source", dict(src))

ge5 = [b for b in master["brands"] if b["count"] >= 5]
lt5 = [b for b in master["brands"] if b["count"] < 5]
print("ge5", len(ge5), dict(Counter(b["status"] for b in ge5)), "sources", dict(Counter(b.get("source") for b in ge5)))
print("lt5", len(lt5), dict(Counter(b["status"] for b in lt5)), "sources", dict(Counter(b.get("source") for b in lt5)))

default_review = [h for h in master["holders"] if "本輪未找到可核對的官方產品網站" in (h.get("evidence") or "")]
print("holders defaulted to review without dedicated search note", len(default_review))
print("sample defaulted holders", [(h["holder"], h["count"]) for h in default_review[:15]])

# holders whose evidence is the default fallback
print("holder evidence samples for review:")
review_holders = [h for h in master["holders"] if h["status"] == "需要人工審查"]
print("review holders", len(review_holders))
print("review holder evidence unique count", len({h.get("evidence") for h in review_holders}))

# products covered
print("brand products", sum(b["count"] for b in master["brands"]))
print("no_tm", master["no_trademark"]["count"], "holders", len(master["no_trademark"]["holders"]))

# audited batches coverage
result_dir = ROOT / "data" / "brand_results"
audited = {}
for name in ["batch_01.json","batch_02.json","batch_03.json","batch_04.json","batch_05.json","batch_06.json","batch_07.json","batch_08.json","batch_07_08.json"]:
    p = result_dir / name
    if p.exists():
        rows = json.loads(p.read_text(encoding="utf-8"))
        print(name, len(rows))
        for r in rows:
            audited[r["brand"]] = r
print("unique audited brands", len(audited))
ge5_names = {b["brand"] for b in inv_brands if b["count"] >= 5}
print("ge5 inventory", len(ge5_names), "audited among ge5", len(ge5_names & set(audited)), "missing ge5", sorted(ge5_names - set(audited))[:30], "count missing", len(ge5_names - set(audited)))
