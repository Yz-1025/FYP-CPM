"""
Crawl HKTVmall listings for registered Chinese patent medicines.

The personal-care zone alone is about 190,000 products, mostly cosmetics.
This crawl covers every listing that mentions an HKC number, plus the medicine
and health catalogues, and a sitewide 中成藥 search. A hit is kept when the
listing has one HKC number, or the registered name or ingredient list matches
one database product. Photos are added only when that product has none yet.
Official name, trademark, ingredients, holder, dosage, and packing text are
left unchanged.

Usage:
  python import_hktv.py
  python import_hktv.py --apply
  python import_hktv.py --from-listed
  python import_hktv.py --scan-rest
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from zhconv import convert as to_simplified

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")

SEARCH_URL = "https://cate-search.hktvmall.com/query/products"
PAGE_SIZE = 60
PAUSE = 0.12
SOURCE = "hktv"
LISTED_PATH = Path(__file__).resolve().parent / "_hktv_listed.jsonl"
REPORT_PATH = Path(__file__).resolve().parent / "_hktv_report.json"
AMBIGUOUS_SNAPSHOT = Path(__file__).resolve().parent / "hktv_ambiguous_116.json"
AMBIGUOUS_LOG = Path(__file__).resolve().parent / "hktv_ambiguous.jsonl"
SCAN_STATE_PATH = Path(__file__).resolve().parent / "_hktv_scan_state.json"
GALLERY_DONE_PATH = Path(__file__).resolve().parent / "_hktv_gallery_done.txt"
RESCAN_DONE_PATH = Path(__file__).resolve().parent / "_hktv_rescan_done.txt"
RESCAN_REPORT_PATH = Path(__file__).resolve().parent / "_hktv_rescan_report.txt"
AMBIGUOUS_RESCAN_PATH = Path(__file__).resolve().parent / "_hktv_ambiguous_rescan.txt"
BLOCK_IMAGES = {"HKC-00105"}
TEXT_KEYS = ("efficacy", "contraindications", "precautions", "storage", "notes")
GALLERY_RE = re.compile(r"galleryImages = (\[.*?\]);")
REMAINING = [
    ("skincare", ":relevance:category:AA13100000000:zone:personalcarenhealth:street:main:"),
    ("personal", ":relevance:category:AA13200000000:zone:personalcarenhealth:street:main:"),
    ("cosmetics", ":relevance:category:AA13500000000:zone:personalcarenhealth:street:main:"),
    ("eyes", ":relevance:category:AA13600000000:zone:personalcarenhealth:street:main:"),
]
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": "https://www.hktvmall.com",
    "Referer": "https://www.hktvmall.com/hktv/zh/search",
}
QUERIES = [
    ("hkc", "HKC-:relevance:street:main:"),
    ("cpm", "中成藥:relevance:street:main:"),
    ("medicine", ":relevance:category:AA13400000000:zone:personalcarenhealth:street:main:"),
    ("health", ":relevance:category:AA13300000000:zone:personalcarenhealth:street:main:"),
]

HKC_RE = re.compile(r"HKC\s*[-–—:：]?\s*(\d{5})", re.IGNORECASE)
HKP_RE = re.compile(r"HKP\s*[-–—:：]?\s*(\d{5})", re.IGNORECASE)
SKIP_TITLE = ("禮券", "優惠券", "現金券", "贈券", "兌換券")
UNIT_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(毫升|ml|mL|ML|克|g|粒|片|膠囊|胶囊|瓶|包|支)",
    re.IGNORECASE,
)
LABEL_RE = re.compile(
    r"(?:^|(?<=[\s。.;；:：,，、\n*☆#【】\-－]))"
    r"(使用注意事項|食用注意事項|注意事項|注意事项|主要功效|功能主治|藥效|药效|功效|主治|功能|儲存方式|貯存方式|保存方法|儲存條件|儲存|貯存|保存|禁忌症|禁忌|免責聲明|免責|免责声明|注意|有效成份|有效成分|主要成份|主要成分|成份|成分)"
)
BOILERPLATE = (
    "平行進口",
    "百分百正貨",
    "放心購買",
    "包裝外盒",
    "外包裝",
    "以上資訊僅供參考",
    "不構成任何醫療建議",
    "圖片只供參考",
    "供應商",
    "自家直接入口",
    "到期日",
)
FOLD = str.maketrans(
    {
        "黃": "黄",
        "臺": "台",
        "裡": "里",
        "裏": "里",
        "國": "国",
        "萬": "万",
        "醫": "医",
        "藥": "药",
        "豐": "丰",
        "姫": "姬",
        "峯": "峰",
    }
)
SECTION_OF = {
    "主要功效": "efficacy",
    "功能主治": "efficacy",
    "藥效": "efficacy",
    "药效": "efficacy",
    "功效": "efficacy",
    "主治": "efficacy",
    "功能": "efficacy",
    "儲存方式": "storage",
    "貯存方式": "storage",
    "保存方法": "storage",
    "儲存條件": "storage",
    "儲存": "storage",
    "貯存": "storage",
    "保存": "storage",
    "禁忌症": "contraindications",
    "禁忌": "contraindications",
    "免責聲明": "precautions",
    "免責": "precautions",
    "免责声明": "precautions",
    "使用注意事項": "notes",
    "食用注意事項": "notes",
    "注意事項": "notes",
    "注意事项": "notes",
    "注意": "notes",
    "有效成份": "herbs",
    "有效成分": "herbs",
    "主要成份": "herbs",
    "主要成分": "herbs",
    "成份": "herbs",
    "成分": "herbs",
}
PRODUCT_FIELDS = {
    "pcmNo": 1,
    "display.name.zh": 1,
    "display.trademark.zh": 1,
    "display.ingredients.zh": 1,
    "display.packings.description.zh": 1,
    "display.packings.images.url": 1,
    "display.images.url": 1,
    "display.efficacy": 1,
    "display.precautions": 1,
    "display.storage": 1,
    "retail.hktv": 1,
}


def post_search(query: str, page: int) -> dict:
    data = urllib.parse.urlencode(
        {
            "query": query,
            "currentPage": page,
            "pageSize": PAGE_SIZE,
            "pageType": "searchResult",
            "lang": "zh",
        }
    ).encode()
    last = None
    for attempt in range(5):
        try:
            request = urllib.request.Request(SEARCH_URL, data=data, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            last = exc
            time.sleep(1 + attempt)
    raise last


def compact(value: str) -> str:
    text = (value or "").translate(FOLD)
    return re.sub(r"[\s　·・,，、。.;；:：()（）\[\]【】*#\-－—_/\\|]", "", text)


def enlarge(url: str) -> str:
    return re.sub(r"_(?:65|96|300|515)(\.(?:jpe?g|png|webp))", r"_1200\1", url or "", flags=re.IGNORECASE)


def product_url(path: str) -> str:
    path = (path or "").split("?")[0].lstrip("/")
    if path.startswith("http"):
        return path
    return "https://www.hktvmall.com/hktv/zh/" + path


def listing_images(product: dict) -> list[str]:
    urls = []
    for image in product.get("images") or []:
        raw = image.get("url") if isinstance(image, dict) else ""
        if not isinstance(raw, str) or "uploadProductImage" not in raw:
            continue
        url = enlarge(raw.split("?")[0])
        if url and url not in urls:
            urls.append(url)
    return urls


def clean_piece(text: str) -> str:
    text = re.split(r"\*?\s*產品詳情請參閱|\*?\s*圖片只供參考|醫療免責聲明", text or "")[0]
    text = re.sub(r"\s+", " ", text).strip(" ：:，,。*;；\n")
    return text.strip()


def sections_and_herbs(summary: str, description: str) -> tuple[dict, list[str]]:
    text = f"{summary or ''} {description or ''}"
    parts = LABEL_RE.split(text)
    sections: dict[str, str] = {}
    herbs: list[str] = []
    index = 1
    while index + 1 < len(parts):
        label = parts[index]
        content = clean_piece(parts[index + 1])
        content = clean_piece(re.split(r"(?:香港|澳門|澳门)?中成[藥药]註冊編號|註冊編號", content)[0])
        index += 2
        key = SECTION_OF.get(label)
        if not key or not content:
            continue
        if content.startswith(("顯著", "產品", "說明", "不足", "方法", "不同", "等")):
            continue
        if key == "herbs":
            content = re.split(r"[。；;]", content)[0]
            for piece in re.split(r"[、,，/]", content):
                piece = re.sub(r"[等及其].*$", "", piece).strip()
                token = compact(piece)
                if len(token) >= 2 and token not in herbs:
                    herbs.append(piece.strip())
            continue
        if "以上資訊僅供參考" in content or "不構成任何醫療建議" in content:
            continue
        if any(phrase in content for phrase in BOILERPLATE):
            continue
        if len(content) < 8:
            continue
        if key == "efficacy" and "。" not in content and "、" not in content and "，" not in content:
            continue
        previous = sections.get(key)
        if previous:
            if content not in previous:
                sections[key] = f"{previous} {content}"
            continue
        sections[key] = content
    return sections, herbs


def slim(product: dict) -> dict | None:
    code = product.get("code") or ""
    name = (product.get("name") or "").strip()
    if not code or not name:
        return None
    return {
        "code": code,
        "name": name,
        "brand": (product.get("brandName") or "").strip(),
        "url": product_url(product.get("url") or ""),
        "summary": product.get("summary") or "",
        "description": (product.get("description") or "")[:8000],
        "packingSpec": product.get("packingSpec") or "",
        "images": listing_images(product),
    }


def list_products(max_pages: int) -> list[dict]:
    found: dict[str, dict] = {}
    for label, query in QUERIES:
        page = 0
        total = None
        while True:
            if max_pages and page >= max_pages:
                break
            try:
                payload = post_search(query, page)
            except Exception as exc:
                print(f"list fail {label} p{page} {exc}", flush=True)
                break
            pagination = payload.get("pagination") or {}
            total = pagination.get("totalNumberOfResults") or total
            products = payload.get("products") or []
            if not products:
                break
            added = 0
            for product in products:
                item = slim(product)
                if not item:
                    continue
                previous = found.get(item["code"])
                if previous is None:
                    found[item["code"]] = item
                    added += 1
                elif len(item["description"]) > len(previous["description"]):
                    found[item["code"]] = item
            print(f"list {label} p{page}: +{added} unique {len(found)} / {total}", flush=True)
            page += 1
            page_count = pagination.get("totalPages") or 0
            if page_count and page >= page_count:
                break
            time.sleep(PAUSE)
    rows = list(found.values())
    with LISTED_PATH.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return rows


def load_listed() -> list[dict]:
    rows = []
    with LISTED_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def display_zh(doc: dict, key: str) -> str:
    return (((doc.get("display") or {}).get(key) or {}).get("zh")) or ""


def has_photo(doc: dict) -> bool:
    display = doc.get("display") or {}
    for image in display.get("images") or []:
        if isinstance(image, dict) and image.get("url"):
            return True
    for packing in display.get("packings") or []:
        for image in packing.get("images") or []:
            if isinstance(image, dict) and image.get("url"):
                return True
    return False


def normalize_unit(unit: str) -> str:
    token = unit.lower()
    if token in {"ml", "毫升"}:
        return "毫升"
    if token in {"g", "克"}:
        return "克"
    if token in {"粒", "膠囊", "胶囊"}:
        return "粒"
    if token == "片":
        return "片"
    if token == "包":
        return "包"
    if token == "瓶":
        return "瓶"
    if token == "支":
        return "支"
    return unit


def quantities(text: str) -> list[tuple[str, str]]:
    found = []
    for match in UNIT_RE.finditer(text or ""):
        number = match.group(1)
        if "." in number:
            number = number.rstrip("0").rstrip(".")
        pair = (number, normalize_unit(match.group(2)))
        if pair not in found:
            found.append(pair)
    return found


def choose_packing(packings: list[dict], size_text: str) -> int | None:
    wanted = [pair for pair in quantities(size_text) if pair[1] not in {"瓶", "支"}]
    if not wanted:
        wanted = quantities(size_text)
    if not wanted:
        return 0 if len(packings) == 1 else None
    hits = []
    for index, packing in enumerate(packings):
        description = ((packing or {}).get("description") or {}).get("zh") or ""
        have = quantities(description)
        if all(pair in have for pair in wanted):
            hits.append((len(have) - len(wanted), index))
    if not hits:
        return 0 if len(packings) == 1 else None
    hits.sort()
    best_extra = hits[0][0]
    best = [index for extra, index in hits if extra == best_extra]
    return best[0] if len(best) == 1 else None


def official_tokens(ingredients: str) -> list[str]:
    tokens = []
    for part in re.split(r"[，,、;；]", ingredients or ""):
        token = compact(part)
        if len(token) >= 2 and token not in tokens:
            tokens.append(token)
    return tokens


def herb_scores(herbs: list[str], ingredients: str) -> tuple[float, float]:
    shop = []
    for herb in herbs:
        token = compact(herb)
        if len(token) >= 2 and token not in shop:
            shop.append(token)
    if not shop:
        return 0, 0
    official = official_tokens(ingredients)
    haystack = official or [compact(ingredients)]
    found = sum(1 for herb in shop if any(herb in item or item in herb for item in haystack if item))
    return found / len(shop), (found / len(official) if official else 0)


def build_trie(words: list[str]) -> dict:
    trie: dict = {}
    for word in words:
        node = trie
        for char in word:
            node = node.setdefault(char, {})
        node.setdefault("$", []).append(word)
    return trie


def find_words(trie: dict, text: str) -> list[str]:
    found = []
    for start in range(len(text)):
        node = trie
        index = start
        while index < len(text) and text[index] in node:
            node = node[text[index]]
            if "$" in node:
                found.extend(node["$"])
            index += 1
    return found


def load_registry(col) -> tuple[dict, dict, dict, dict]:
    by_pcm = {}
    by_name: dict[str, list[dict]] = {}
    by_herb: dict[str, list[dict]] = {}
    for doc in col.find({}, PRODUCT_FIELDS):
        by_pcm[doc.get("pcmNo")] = doc
        name = compact(display_zh(doc, "name"))
        if len(name) >= 2:
            by_name.setdefault(name, []).append(doc)
        for token in official_tokens(display_zh(doc, "ingredients"))[:6]:
            by_herb.setdefault(token, []).append(doc)
    return by_pcm, by_name, build_trie(list(by_name)), by_herb


def numbers_in(item: dict) -> list[str]:
    text = " ".join([item.get("name") or "", item.get("summary") or "", item.get("description") or ""])
    found = []
    for pattern in (HKC_RE, HKP_RE):
        for number in pattern.findall(text):
            code = f"HKC-{number}"
            if code not in found:
                found.append(code)
    return found


def trademark_parts(doc: dict) -> list[str]:
    raw = display_zh(doc, "trademark")
    parts = [compact(part) for part in re.split(r"[\s/／]+", raw or "") if len(compact(part)) >= 2]
    whole = compact(raw)
    if len(whole) >= 2 and whole not in parts:
        parts.append(whole)
    return parts


def trademark_hit(doc: dict, haystack: str) -> bool:
    return any(part in haystack for part in trademark_parts(doc))


def brand_agrees(doc: dict, haystack: str, brand_key: str) -> bool:
    parts = trademark_parts(doc)
    if not parts or not brand_key:
        return True
    if any(part in haystack or part in brand_key or brand_key in part for part in parts):
        return True
    return False


def close_title(title_key: str, name_key: str) -> bool:
    return bool(name_key) and name_key in title_key and len(title_key) - len(name_key) <= 8


def match_item(item: dict, by_pcm: dict, by_name: dict, trie: dict, by_herb: dict) -> dict:
    sections, herbs = sections_and_herbs(item.get("summary") or "", item.get("description") or "")
    title_key = compact(item.get("name") or "")
    brand_key = compact(item.get("brand") or "")
    haystack = title_key + brand_key
    base = {
        "code": item["code"],
        "title": item["name"],
        "brand": item.get("brand") or "",
        "url": item["url"],
        "hkc": numbers_in(item),
        "herbs": herbs,
        "packSize": " ".join(part for part in (item.get("packingSpec") or "", item.get("name") or "") if part),
        "sections": sections,
        "images": item.get("images") or [],
    }
    if any(word in (item.get("name") or "") for word in SKIP_TITLE):
        return {**base, "status": "unmatched"}
    chosen = None
    how = ""
    if len(base["hkc"]) == 1:
        chosen = by_pcm.get(base["hkc"][0])
        how = "hkc" if chosen else ""
    elif len(base["hkc"]) > 1:
        return {**base, "status": "ambiguous_hkc", "candidates": base["hkc"]}

    if chosen is None:
        found = []
        for name in find_words(trie, title_key):
            if name not in found:
                found.append(name)
        if found:
            longest = max(len(name) for name in found)
            names = [name for name in found if len(name) == longest]
            docs = []
            for name in names:
                docs.extend(by_name.get(name) or [])
            unique = {doc.get("pcmNo"): doc for doc in docs}
            if len(unique) == 1:
                only = next(iter(unique.values()))
                name_key = names[0]
                agrees = brand_agrees(only, haystack, brand_key)
                trademark_known = bool(trademark_parts(only))
                if agrees and (
                    title_key == name_key
                    or (longest >= 4 and (trademark_hit(only, haystack) or close_title(title_key, name_key)) and (trademark_known or not brand_key))
                    or (longest < 4 and trademark_hit(only, haystack) and close_title(title_key, name_key))
                ):
                    chosen = only
                    how = "name"
            elif longest >= 4:
                branded = [doc for doc in unique.values() if trademark_hit(doc, haystack) and brand_agrees(doc, haystack, brand_key)]
                branded_ids = {doc.get("pcmNo"): doc for doc in branded}
                if len(branded_ids) == 1:
                    chosen = next(iter(branded_ids.values()))
                    how = "name"
                elif branded_ids:
                    return {**base, "status": "ambiguous", "candidates": sorted(branded_ids)[:12]}

    if chosen is None and len(herbs) >= 4:
        pool = []
        seen = set()
        for herb in herbs[:4]:
            for doc in by_herb.get(compact(herb), []):
                pcm = doc.get("pcmNo")
                if pcm not in seen:
                    seen.add(pcm)
                    pool.append(doc)
        ranked = []
        for doc in pool:
            shop_ratio, official_ratio = herb_scores(herbs, display_zh(doc, "ingredients"))
            if shop_ratio == 1 and official_ratio == 1:
                ranked.append(doc)
        unique = {doc.get("pcmNo"): doc for doc in ranked}
        if len(unique) == 1:
            only = next(iter(unique.values()))
            official_key = compact(display_zh(only, "name"))
            if brand_agrees(only, haystack, brand_key) and (
                official_key in title_key or title_key in official_key or trademark_hit(only, haystack)
            ):
                chosen = only
                how = "ingredients"
        elif len(unique) > 1:
            return {**base, "status": "ambiguous", "candidates": sorted(unique)[:12]}

    if chosen is None:
        return {**base, "status": "unmatched"}

    packings = (chosen.get("display") or {}).get("packings") or []
    index = choose_packing(packings, base["packSize"])
    description = ""
    if index is not None and index < len(packings):
        description = ((packings[index].get("description") or {}).get("zh")) or ""
    return {
        **base,
        "pcmNo": chosen.get("pcmNo"),
        "official": display_zh(chosen, "name"),
        "trademark": display_zh(chosen, "trademark"),
        "match": how,
        "packingIndex": index,
        "packing": description,
        "hasPhoto": has_photo(chosen),
        "status": "matched",
    }


def retail_text(value: str) -> dict | None:
    cleaned = clean_piece(value)
    if not cleaned:
        return None
    return {"zh": cleaned, "en": None, "sc": to_simplified(cleaned, "zh-cn"), "source": SOURCE}


def cosmos_write(col, operation):
    for attempt in range(6):
        try:
            return operation()
        except PyMongoError as exc:
            if "16500" not in str(exc) and "429" not in str(exc):
                raise
            time.sleep(1 + attempt)
    raise RuntimeError("Cosmos rejected the write")


def apply_matches(col, rows: list[dict]) -> None:
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        if row.get("status") == "matched" and row.get("pcmNo"):
            grouped.setdefault(row["pcmNo"], []).append(row)
    updated = 0
    images_added = 0
    images_kept = 0
    for pcm_no, group in grouped.items():
        doc = col.find_one({"pcmNo": pcm_no}, PRODUCT_FIELDS)
        if not doc:
            continue
        group.sort(key=lambda row: (row.get("match") == "hkc", len(row.get("sections") or {}), len(row.get("images") or [])))
        already = bool((doc.get("retail") or {}).get("hktv"))
        if already and has_photo(doc):
            images_kept += 1
            continue
        best = group[-1]
        display = doc.get("display") or {}
        fields = {}
        if not already:
            fields["retail.hktv"] = {"name": best["title"], "url": best["url"], "brand": best.get("brand") or ""}
            merged = {}
            for row in group:
                for key, value in (row.get("sections") or {}).items():
                    merged.setdefault(key, value)
            for key, value in merged.items():
                block = retail_text(value)
                if not block:
                    continue
                current = display.get(key) or {}
                if current.get("zh") and current.get("source") not in (None, "", SOURCE):
                    continue
                fields[f"display.{key}"] = block
        photo = has_photo(doc)
        if photo:
            images_kept += 1
        else:
            placed = False
            packings = display.get("packings") or []
            for row in group:
                images = [{"url": url, "source": SOURCE, "caption": None} for url in row.get("images") or []]
                index = row.get("packingIndex")
                if not images or index is None or not (0 <= index < len(packings)):
                    continue
                fields[f"display.packings.{index}.images"] = images
                placed = True
            if not placed:
                images = [{"url": url, "source": SOURCE, "caption": None} for url in best.get("images") or []]
                if images and len(packings) == 1:
                    fields["display.packings.0.images"] = images
                    placed = True
                elif images:
                    fields["display.images"] = images
                    placed = True
            if placed:
                images_added += 1
        if not fields:
            continue
        cosmos_write(
            col,
            lambda pcm_no=pcm_no, fields=fields: col.update_one({"pcmNo": pcm_no}, {"$set": fields}),
        )
        updated += 1
        time.sleep(0.08)
    print(f"updated {updated} images_added {images_added} images_kept {images_kept}", flush=True)


def repair_text(col) -> None:
    listed = {row["code"]: row for row in load_listed()}
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    grouped: dict[str, list[str]] = {}
    for row in report:
        if row.get("status") == "matched" and row.get("pcmNo") and row.get("code"):
            grouped.setdefault(row["pcmNo"], [])
            if row["code"] not in grouped[row["pcmNo"]]:
                grouped[row["pcmNo"]].append(row["code"])
    changed = 0
    for pcm_no, codes in grouped.items():
        sections: dict[str, str] = {}
        for code in codes:
            item = listed.get(code)
            if not item:
                continue
            parsed, _herbs = sections_and_herbs(item.get("summary") or "", item.get("description") or "")
            for key, value in parsed.items():
                if key not in sections or len(value) > len(sections[key]):
                    sections[key] = value
        doc = col.find_one(
            {"pcmNo": pcm_no},
            {"display.efficacy": 1, "display.precautions": 1, "display.storage": 1},
        )
        if not doc:
            continue
        display = doc.get("display") or {}
        sets = {}
        unsets = {}
        for key in ("efficacy", "precautions", "storage"):
            current = display.get(key) or {}
            if current.get("source") not in (None, "", SOURCE) and current.get("zh"):
                continue
            block = retail_text(sections.get(key, ""))
            if block and current.get("source") in (None, "", SOURCE):
                if current.get("zh") != block["zh"] or current.get("source") != SOURCE:
                    sets[f"display.{key}"] = block
            elif current.get("source") == SOURCE:
                unsets[f"display.{key}"] = ""
        if not sets and not unsets:
            continue
        update = {}
        if sets:
            update["$set"] = sets
        if unsets:
            update["$unset"] = unsets
        cosmos_write(col, lambda pcm_no=pcm_no, update=update: col.update_one({"pcmNo": pcm_no}, update))
        changed += 1
        time.sleep(0.08)
    print(f"repaired {changed}", flush=True)


def known_codes() -> set[str]:
    codes = set()
    if not LISTED_PATH.exists():
        return codes
    with LISTED_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                codes.add(json.loads(line)["code"])
    return codes


def append_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def ambiguous_record(row: dict) -> dict:
    return {
        "status": row.get("status"),
        "code": row.get("code"),
        "title": row.get("title"),
        "brand": row.get("brand") or "",
        "url": row.get("url"),
        "hkc": row.get("hkc") or [],
        "candidates": row.get("candidates") or [],
    }


def seed_ambiguous_log() -> None:
    if AMBIGUOUS_LOG.exists() or not AMBIGUOUS_SNAPSHOT.exists():
        return
    rows = json.loads(AMBIGUOUS_SNAPSHOT.read_text(encoding="utf-8"))
    append_jsonl(AMBIGUOUS_LOG, rows)


def save_state(state: dict) -> None:
    SCAN_STATE_PATH.write_text(json.dumps(state), encoding="utf-8")


def list_remaining() -> bool:
    known = known_codes()
    state = {"index": 0, "page": 0, "listed": len(known)}
    if SCAN_STATE_PATH.exists():
        state.update(json.loads(SCAN_STATE_PATH.read_text(encoding="utf-8")))
    if "matched_through" not in state:
        state["matched_through"] = len(known)
    index = int(state.get("index") or 0)
    page = int(state.get("page") or 0)
    print(f"resume index {index} page {page} known {len(known)}", flush=True)
    while index < len(REMAINING):
        label, query = REMAINING[index]
        try:
            payload = post_search(query, page)
        except Exception as exc:
            state.update({"index": index, "page": page, "listed": len(known)})
            save_state(state)
            print(f"list fail {label} p{page} {exc}", flush=True)
            return False
        pagination = payload.get("pagination") or {}
        products = payload.get("products") or []
        total = pagination.get("totalNumberOfResults")
        if not products:
            print(f"scan {label} done listed {len(known)}", flush=True)
            index += 1
            page = 0
            state.update({"index": index, "page": page, "listed": len(known)})
            save_state(state)
            continue
        fresh = []
        for product in products:
            item = slim(product)
            if not item or item["code"] in known:
                continue
            known.add(item["code"])
            fresh.append(item)
        if fresh:
            append_jsonl(LISTED_PATH, fresh)
        page += 1
        state.update({"index": index, "page": page, "listed": len(known)})
        save_state(state)
        print(f"scan {label} p{page - 1}: +{len(fresh)} listed {len(known)} / {total}", flush=True)
        page_count = pagination.get("totalPages") or 0
        if page_count and page >= page_count:
            print(f"scan {label} done listed {len(known)}", flush=True)
            index += 1
            page = 0
            state.update({"index": index, "page": page, "listed": len(known)})
            save_state(state)
        else:
            time.sleep(PAUSE)
    print(f"list finished {len(known)}", flush=True)
    return True


def settle_remaining(col, by_pcm, by_name, trie, by_herb) -> None:
    seed_ambiguous_log()
    state = json.loads(SCAN_STATE_PATH.read_text(encoding="utf-8")) if SCAN_STATE_PATH.exists() else {}
    start = int(state.get("matched_through") or 0)
    pending = []
    with LISTED_PATH.open(encoding="utf-8") as handle:
        for index, line in enumerate(handle):
            if index < start or not line.strip():
                continue
            pending.append(json.loads(line))
    print(f"settle {len(pending)} from line {start}", flush=True)
    rows = [match_item(item, by_pcm, by_name, trie, by_herb) for item in pending]
    counts: dict[str, int] = {}
    matched_how: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
        if row["status"] == "matched":
            matched_how[row.get("match") or ""] = matched_how.get(row.get("match") or "", 0) + 1
    apply_matches(col, rows)
    fresh = [ambiguous_record(row) for row in rows if row.get("status") in ("ambiguous", "ambiguous_hkc")]
    if fresh:
        append_jsonl(AMBIGUOUS_LOG, fresh)
    state["matched_through"] = start + len(pending)
    state["settle_counts"] = counts
    state["settle_matched"] = matched_how
    state["settle_ambiguous"] = len(fresh)
    save_state(state)
    print(f"settle counts {counts} matched {matched_how} ambiguous {len(fresh)}", flush=True)


def image_key(url: str) -> str:
    return re.sub(r"_(?:65|96|300|515|1200)\.(?:jpe?g|png|webp)$", "", (url or "").split("?")[0], flags=re.IGNORECASE)


def hktv_only(images) -> bool:
    present = [image for image in images or [] if isinstance(image, dict) and image.get("url")]
    return bool(present) and all(image.get("source") == SOURCE for image in present)


def gallery_urls(html: str) -> list[str]:
    match = GALLERY_RE.search(html or "")
    if not match:
        return []
    urls = []
    seen = set()
    for item in json.loads(match.group(1)):
        raw = ((item.get("superZoom") or {}).get("url") or (item.get("product") or {}).get("url") or "")
        if "uploadProductImage" not in raw:
            continue
        url = enlarge(raw.split("?")[0])
        key = image_key(url)
        if not key or key in seen:
            continue
        seen.add(key)
        urls.append(url)
    return urls


def fetch_gallery(url: str) -> list[str]:
    code = (url or "").split("?")[0].rstrip("/").split("/p/")[-1]
    page = f"https://www.hktvmall.com/hktv/zh/p/{code}" if code else url
    request = urllib.request.Request(page, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.hktvmall.com/"})
    with urllib.request.urlopen(request, timeout=60) as response:
        html = response.read().decode("utf-8", "replace")
    if "galleryImages" not in html:
        raise RuntimeError("no gallery")
    return gallery_urls(html)


def merge_gallery(images: list[dict], gallery: list[str]) -> list[dict]:
    merged = list(images or [])
    seen = {image_key(image.get("url")) for image in merged if isinstance(image, dict)}
    for url in gallery:
        key = image_key(url)
        if key in seen:
            continue
        merged.append({"url": url, "source": SOURCE, "caption": None})
        seen.add(key)
    return merged


def fill_gallery(col) -> None:
    done = set()
    if GALLERY_DONE_PATH.exists():
        done = {line.strip() for line in GALLERY_DONE_PATH.read_text(encoding="utf-8").splitlines() if line.strip()}
    updated = 0
    added = 0
    unchanged = 0
    failed = 0
    seen = 0
    cursor = col.find(
        {"retail.hktv.url": {"$exists": True}},
        {"pcmNo": 1, "retail.hktv.url": 1, "display.images": 1, "display.packings.images": 1},
    )
    work = []
    for doc in cursor:
        pcm_no = doc.get("pcmNo")
        if not pcm_no or pcm_no in done:
            continue
        display = doc.get("display") or {}
        targets = []
        if hktv_only(display.get("images")):
            targets.append(("display.images", display.get("images") or []))
        for index, packing in enumerate(display.get("packings") or []):
            if hktv_only(packing.get("images")):
                targets.append((f"display.packings.{index}.images", packing.get("images") or []))
        if targets:
            work.append((pcm_no, ((doc.get("retail") or {}).get("hktv") or {}).get("url") or "", targets))
    print(f"gallery queue {len(work)}", flush=True)
    for pcm_no, url, targets in work:
        seen += 1
        try:
            gallery = fetch_gallery(url)
        except Exception as exc:
            failed += 1
            print(f"gallery fail {pcm_no} {exc}", flush=True)
            time.sleep(0.4)
            continue
        fields = {}
        extra = 0
        for path, images in targets:
            merged = merge_gallery(images, gallery)
            if len(merged) > len(images):
                fields[path] = merged
                extra += len(merged) - len(images)
        if fields:
            cosmos_write(
                col,
                lambda pcm_no=pcm_no, fields=fields: col.update_one({"pcmNo": pcm_no}, {"$set": fields}),
            )
            updated += 1
            added += extra
            time.sleep(0.08)
        else:
            unchanged += 1
        with GALLERY_DONE_PATH.open("a", encoding="utf-8") as handle:
            handle.write(pcm_no + "\n")
        done.add(pcm_no)
        if seen % 25 == 0:
            print(f"gallery {seen} updated {updated} added {added} unchanged {unchanged} failed {failed}", flush=True)
        time.sleep(0.12)
    print(f"gallery done seen {seen} updated {updated} added {added} unchanged {unchanged} failed {failed}", flush=True)


def html_to_text(value: str) -> str:
    text = value or ""
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</(div|p|li|tr|h\d)>", "\n", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text).replace("\u00a0", " ")
    return re.sub(r"[ \t]+", " ", text)


def extract_object(page: str, marker: str) -> dict | None:
    start = page.find(marker)
    if start < 0:
        return None
    start = page.find("{", start)
    if start < 0:
        return None
    depth = 0
    in_string = False
    escaped = False
    for index, char in enumerate(page[start:], start):
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return json.loads(page[start : index + 1])
    return None


def detail_page_url(url: str) -> str:
    code = (url or "").split("?")[0].rstrip("/").split("/p/")[-1]
    if not code:
        return url
    return f"https://www.hktvmall.com/hktv/zh/p/{code}"


def fetch_html(url: str) -> str:
    request = urllib.request.Request(
        detail_page_url(url),
        headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.hktvmall.com/"},
    )
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read().decode("utf-8", "replace")
        except Exception as exc:
            last = exc
            time.sleep(1 + attempt)
    raise last


def product_image_urls(data: dict | None, page: str) -> list[str]:
    urls = gallery_urls(page)
    seen = {image_key(url) for url in urls}
    for image in (data or {}).get("images") or []:
        raw = image.get("url") if isinstance(image, dict) else ""
        if not isinstance(raw, str):
            continue
        if "uploadProductImage" not in raw and "hktv-img.com" not in raw and "/images/HKTV/" not in raw:
            continue
        url = enlarge(raw.split("?")[0])
        key = image_key(url)
        if not key or key in seen:
            continue
        seen.add(key)
        urls.append(url)
    return urls


def detail_sections(page: str) -> tuple[dict, dict | None]:
    data = extract_object(page, "productData = ")
    if not data:
        return {}, None
    summary = html_to_text(data.get("summary") or "")
    description = html_to_text(data.get("description") or "")
    sections, _herbs = sections_and_herbs(summary, description)
    return sections, data


def text_updates(display: dict, sections: dict) -> tuple[dict, dict]:
    sets = {}
    unsets = {}
    if not sections:
        return sets, unsets
    for key in TEXT_KEYS:
        current = display.get(key) or {}
        source = current.get("source")
        if current.get("zh") and source not in (None, "", SOURCE):
            continue
        block = retail_text(sections.get(key, ""))
        if block:
            if current.get("zh") != block["zh"] or source != SOURCE:
                sets[f"display.{key}"] = block
        elif source == SOURCE:
            unsets[f"display.{key}"] = ""
    return sets, unsets


def rescan_details(col, limit: int) -> None:
    done = set()
    if RESCAN_DONE_PATH.exists():
        done = {line.strip() for line in RESCAN_DONE_PATH.read_text(encoding="utf-8").splitlines() if line.strip()}
    cursor = col.find(
        {"retail.hktv.url": {"$exists": True}},
        {
            "pcmNo": 1,
            "retail.hktv.url": 1,
            "display.images": 1,
            "display.packings.images": 1,
            "display.efficacy": 1,
            "display.contraindications": 1,
            "display.precautions": 1,
            "display.storage": 1,
            "display.notes": 1,
        },
    )
    work = []
    for doc in cursor:
        pcm_no = doc.get("pcmNo")
        url = ((doc.get("retail") or {}).get("hktv") or {}).get("url") or ""
        if pcm_no and url and pcm_no not in done:
            work.append(doc)
    if limit:
        work = work[:limit]
    print(f"rescan queue {len(work)}", flush=True)
    updated = 0
    images_added = 0
    unchanged = 0
    failed = 0
    with RESCAN_REPORT_PATH.open("a", encoding="utf-8") as report:
        for seen, doc in enumerate(work, start=1):
            pcm_no = doc.get("pcmNo")
            url = ((doc.get("retail") or {}).get("hktv") or {}).get("url") or ""
            try:
                page = fetch_html(url)
                sections, _data = detail_sections(page)
            except Exception as exc:
                failed += 1
                report.write(f"FAIL {pcm_no} {exc}\n")
                print(f"rescan fail {pcm_no} {exc}", flush=True)
                time.sleep(0.4)
                continue
            display = doc.get("display") or {}
            sets, unsets = text_updates(display, sections)
            added = 0
            if pcm_no not in BLOCK_IMAGES and not has_photo(doc):
                gallery = product_image_urls(_data, page)
                if gallery:
                    sets["display.images"] = [{"url": image, "source": SOURCE, "caption": None} for image in gallery]
                    added = len(gallery)
            if sets or unsets:
                update = {}
                if sets:
                    update["$set"] = sets
                if unsets:
                    update["$unset"] = unsets
                cosmos_write(
                    col,
                    lambda pcm_no=pcm_no, update=update: col.update_one({"pcmNo": pcm_no}, update),
                )
                updated += 1
                images_added += added
                time.sleep(0.08)
                keys = ",".join(path.split(".")[-1] for path in list(sets) + list(unsets))
                report.write(f"UPDATE {pcm_no} {keys} images {added}\n")
            else:
                unchanged += 1
                report.write(f"SAME {pcm_no}\n")
            with RESCAN_DONE_PATH.open("a", encoding="utf-8") as handle:
                handle.write(pcm_no + "\n")
            if seen % 25 == 0:
                print(
                    f"rescan {seen} updated {updated} images {images_added} unchanged {unchanged} failed {failed}",
                    flush=True,
                )
            time.sleep(0.12)
    print(
        f"rescan done seen {len(work)} updated {updated} images {images_added} unchanged {unchanged} failed {failed}",
        flush=True,
    )


def rescan_ambiguous(col, by_pcm, by_name, trie, by_herb, limit: int) -> None:
    rows = []
    seen = set()
    if AMBIGUOUS_LOG.exists():
        for line in AMBIGUOUS_LOG.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            code = row.get("code")
            if code and code not in seen:
                seen.add(code)
                rows.append(row)
    linked_urls = set()
    for doc in col.find({"retail.hktv.url": {"$exists": True}}, {"retail.hktv.url": 1}):
        url = ((doc.get("retail") or {}).get("hktv") or {}).get("url") or ""
        if url:
            linked_urls.add(detail_page_url(url))
    pending = [row for row in rows if detail_page_url(row.get("url") or "") not in linked_urls]
    if limit:
        pending = pending[:limit]
    print(f"ambiguous queue {len(pending)}", flush=True)
    adopted = 0
    still = 0
    failed = 0
    with AMBIGUOUS_RESCAN_PATH.open("w", encoding="utf-8") as report:
        for row in pending:
            url = row.get("url") or ""
            try:
                page = fetch_html(url)
                data = extract_object(page, "productData = ") or {}
                item = {
                    "code": data.get("code") or row.get("code"),
                    "name": data.get("name") or row.get("title") or "",
                    "brand": data.get("brandName") or row.get("brand") or "",
                    "url": url,
                    "summary": html_to_text(data.get("summary") or ""),
                    "description": html_to_text(data.get("description") or ""),
                    "packingSpec": "",
                    "images": product_image_urls(data, page),
                }
                matched = match_item(item, by_pcm, by_name, trie, by_herb)
            except Exception as exc:
                failed += 1
                report.write(f"FAIL {row.get('code')} {exc}\n")
                time.sleep(0.4)
                continue
            status = matched.get("status")
            if status != "matched":
                still += 1
                candidates = ",".join(matched.get("candidates") or matched.get("hkc") or [])
                report.write(f"STILL {row.get('code')} {status} {candidates} {row.get('title')}\n")
                time.sleep(0.12)
                continue
            pcm_no = matched.get("pcmNo")
            doc = col.find_one(
                {"pcmNo": pcm_no},
                {
                    "pcmNo": 1,
                    "retail.hktv": 1,
                    "display.images": 1,
                    "display.packings.images": 1,
                    "display.efficacy": 1,
                    "display.contraindications": 1,
                    "display.precautions": 1,
                    "display.storage": 1,
                    "display.notes": 1,
                },
            )
            if not doc:
                report.write(f"MISSING {pcm_no} {row.get('code')}\n")
                continue
            already = bool((doc.get("retail") or {}).get("hktv"))
            sets, unsets = text_updates(doc.get("display") or {}, matched.get("sections") or {})
            if not already:
                sets["retail.hktv"] = {
                    "name": matched.get("title") or "",
                    "url": url,
                    "brand": matched.get("brand") or "",
                }
            if pcm_no not in BLOCK_IMAGES and not has_photo(doc) and not already:
                images = [{"url": image, "source": SOURCE, "caption": None} for image in matched.get("images") or []]
                if images:
                    sets["display.images"] = images
            if not sets and not unsets:
                report.write(f"SAME {pcm_no} {row.get('code')}\n")
                time.sleep(0.12)
                continue
            update = {}
            if sets:
                update["$set"] = sets
            if unsets:
                update["$unset"] = unsets
            cosmos_write(col, lambda pcm_no=pcm_no, update=update: col.update_one({"pcmNo": pcm_no}, update))
            adopted += 1
            report.write(f"ADOPT {pcm_no} {matched.get('match')} {row.get('code')}\n")
            time.sleep(0.12)
        report.write(f"adopted {adopted} still {still} failed {failed}\n")
    print(f"ambiguous adopted {adopted} still {still} failed {failed}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--from-listed", action="store_true")
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--scan-rest", action="store_true")
    parser.add_argument("--fill-images", action="store_true")
    parser.add_argument("--rescan", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--batch", type=int, default=500)
    parser.add_argument("--max-pages", type=int, default=0)
    args = parser.parse_args()
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

    if args.rescan:
        client = MongoClient(URI, tls=True)
        col = client[DB_NAME][COLLECTION]
        rescan_details(col, args.limit)
        by_pcm, by_name, trie, by_herb = load_registry(col)
        rescan_ambiguous(col, by_pcm, by_name, trie, by_herb, args.limit)
        client.close()
        return

    if args.fill_images:
        client = MongoClient(URI, tls=True)
        col = client[DB_NAME][COLLECTION]
        fill_gallery(col)
        client.close()
        return

    if args.scan_rest:
        if not list_remaining():
            raise SystemExit("Listing stopped before the remaining categories were finished")
        client = MongoClient(URI, tls=True)
        col = client[DB_NAME][COLLECTION]
        by_pcm, by_name, trie, by_herb = load_registry(col)
        print(f"registry {len(by_pcm)}", flush=True)
        settle_remaining(col, by_pcm, by_name, trie, by_herb)
        client.close()
        return

    if args.from_listed:
        listed = load_listed()
        print(f"loaded {len(listed)}", flush=True)
    else:
        listed = list_products(args.max_pages)
        print(f"listed {len(listed)}", flush=True)

    client = MongoClient(URI, tls=True)
    col = client[DB_NAME][COLLECTION]
    by_pcm, by_name, trie, by_herb = load_registry(col)
    print(f"registry {len(by_pcm)}", flush=True)
    rows = [match_item(item, by_pcm, by_name, trie, by_herb) for item in listed]
    counts: dict[str, int] = {}
    matched_how: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
        if row["status"] == "matched":
            matched_how[row.get("match") or ""] = matched_how.get(row.get("match") or "", 0) + 1
    kept = [row for row in rows if row["status"] != "unmatched"]
    REPORT_PATH.write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    print(f"counts {counts} matched {matched_how} report {REPORT_PATH.name}", flush=True)
    if args.repair:
        repair_text(col)
    elif args.apply:
        apply_matches(col, rows)
    client.close()


if __name__ == "__main__":
    main()
