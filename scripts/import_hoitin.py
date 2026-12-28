"""
Crawl Hoitin (海天濃縮中藥) for the 海天 and 海豐 catalogues.

Product pages are matched to the registry by HKC number, or, when that is
absent, by the registered name or ingredient list of a 海天 / 海豐 product.
Photos go on the packing whose size is stated on the page. Efficacy,
disclaimer, and storage are stored once. Official name, trademark,
ingredients, holder, dosage, and packing text are left unchanged.

Usage:
  python import_hoitin.py
  python import_hoitin.py --apply
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import re
import time
import urllib.request
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from zhconv import convert as to_simplified

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")

BASE = "https://www.hoitin2u.com"
LIST_ROOTS = [
    BASE + "/ht_zh_hk/concentrated-chinese-medicine",
    BASE + "/ht_zh_hk/concentrated-chinese-medicine/brands-hoitin",
    BASE + "/ht_zh_hk/concentrated-chinese-medicine/brands-sinfung",
    BASE + "/ht_zh_hk/hoitin-products",
    BASE + "/ht_zh_hk/hoitin-products/other-medicines",
    BASE + "/ht_zh_hk/hoitin-products/food-flower-tea",
    BASE + "/ht_zh_hk/hoitin-products/ackaging-dispensing-equipment",
]
HEADERS = {"User-Agent": "Mozilla/5.0"}
PAUSE = 0.25
PAGE_LIMIT = 30
REPORT_PATH = Path(__file__).resolve().parent / "_hoitin_report.json"
PARSED_PATH = Path(__file__).resolve().parent / "_hoitin_parsed.json"
SOURCE = "hoitin"
ALLOWED_BRANDS = {"海天", "海天牌", "海豐", "海丰", "海豐牌", "海丰牌", "仙豐", "仙丰"}
BRAND_TRADEMARKS = ["海天", "海天牌", "海豐", "海丰", "海豐牌", "海丰牌"]
SKIP_CATEGORY_PREFIXES = (
    "hoitin-help",
    "hoitin-about-us",
    "hoitin-contact",
    "customer",
    "checkout",
    "catalogsearch",
    "review",
    "wishlist",
    "sales",
    "catalog/product",
)

HKC_RE = re.compile(r"HKC-\d{5}", re.IGNORECASE)
PRODUCT_LINK_RE = re.compile(r'class="product-item-link" href="([^"]+)"')
TAG_RE = re.compile(r"<[^>]+>")
GALLERY_RE = re.compile(
    r'"mage/gallery/gallery"\s*:\s*\{.*?"data"\s*:\s*(\[.*?\])\s*,\s*"options"',
    re.DOTALL,
)
UNIT_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(毫升|ml|mL|ML|克|(?<![包])g|粒|片|膠囊|胶囊|瓶|包)",
    re.IGNORECASE,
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
    }
)
SECTION_LABELS = {
    "功效": "efficacy",
    "功能": "efficacy",
    "藥效": "efficacy",
    "药效": "efficacy",
    "主治": "efficacy",
    "免責聲明": "precautions",
    "免責": "precautions",
    "免责声明": "precautions",
    "注意事項": "precautions",
    "注意事项": "precautions",
    "儲存方式": "storage",
    "儲存": "storage",
    "保存方法": "storage",
    "保存": "storage",
}


def fetch(url: str) -> str:
    last = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=40) as response:
                return response.read().decode("utf-8", "replace")
        except Exception as exc:
            last = exc
            time.sleep(1 + attempt)
    raise last


def with_query(url: str, **extra: str) -> str:
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    query.update(extra)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), ""))


def plain(value: str) -> str:
    text = TAG_RE.sub("", value or "")
    text = html_lib.unescape(text).replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def compact(value: str) -> str:
    text = (value or "").translate(FOLD)
    return re.sub(r"[\s　·・,，、。.;；:：()（）\[\]【】]", "", text)


def category_urls(body: str) -> list[str]:
    found = []
    for href in re.findall(r'href="(https://www\.hoitin2u\.com/ht_zh_hk/[^"#]+)"', body):
        href = html_lib.unescape(href).split("?")[0].rstrip("/")
        slug = href.removeprefix(BASE + "/ht_zh_hk/").strip("/")
        if "/" not in slug or any(slug.startswith(prefix) for prefix in SKIP_CATEGORY_PREFIXES):
            continue
        if href not in found:
            found.append(href)
    return found


def list_product_urls() -> list[str]:
    seen: list[str] = []
    known: set[str] = set()
    queue = list(LIST_ROOTS)
    queued = set(LIST_ROOTS)
    while queue:
        root = queue.pop(0)
        page = 1
        root_seen: set[str] = set()
        while page <= 80:
            url = with_query(root, product_list_limit=str(PAGE_LIMIT), p=str(page))
            try:
                body = fetch(url)
            except Exception as exc:
                print(f"list fail {url} {exc}", flush=True)
                break
            if page == 1:
                for href in category_urls(body):
                    if href not in queued:
                        queued.add(href)
                        queue.append(href)
            page_slugs = []
            found = 0
            for href in PRODUCT_LINK_RE.findall(body):
                href = html_lib.unescape(href).split("?")[0].rstrip("/")
                if not href.startswith(BASE + "/ht_zh_hk/"):
                    continue
                slug = href.removeprefix(BASE + "/ht_zh_hk/").strip("/")
                if not slug or "/" in slug:
                    continue
                page_slugs.append(slug)
                if slug in known:
                    continue
                known.add(slug)
                seen.append(href)
                found += 1
            fresh = [slug for slug in page_slugs if slug not in root_seen]
            root_seen.update(page_slugs)
            print(
                f"list {root.removeprefix(BASE + '/ht_zh_hk/')} p{page}: {found} new, {len(page_slugs)} on page",
                flush=True,
            )
            if not page_slugs or not fresh:
                break
            page += 1
            time.sleep(PAUSE)
        time.sleep(PAUSE)
    return seen


def slice_between(body: str, start: str, end: str) -> str:
    begin = body.find(start)
    if begin < 0:
        return ""
    finish = body.find(end, begin + len(start))
    if finish < 0:
        finish = begin + 20000
    return body[begin:finish]


def table_pairs(chunk: str) -> dict[str, str]:
    pairs = {}
    for label, info in re.findall(
        r"<t[dh][^>]*>(.*?)</t[dh]>\s*<t[dh][^>]*>(.*?)</t[dh]>",
        chunk,
        re.IGNORECASE | re.DOTALL,
    ):
        key = plain(label)
        value = plain(info)
        if key and value:
            pairs[key] = value
    return pairs


def cell_after(chunk: str, class_name: str) -> str:
    match = re.search(
        rf'class="{class_name}"[\s\S]*?<td class="detail">([\s\S]*?)</td>',
        chunk,
        re.IGNORECASE,
    )
    return plain(match.group(1)) if match else ""


def images_from(body: str) -> list[str]:
    match = GALLERY_RE.search(body)
    if not match:
        return []
    try:
        rows = json.loads(match.group(1))
    except json.JSONDecodeError:
        return []
    urls = []
    for row in rows:
        raw = row.get("full") or row.get("img") or ""
        if not isinstance(raw, str) or "/media/catalog/product/" not in raw:
            continue
        url = raw.replace("\\/", "/").split("?")[0]
        if url not in urls:
            urls.append(url)
    return urls


def section_key(label: str) -> str:
    key = re.sub(r"[\s：:]", "", label or "")
    if key in SECTION_LABELS:
        return SECTION_LABELS[key]
    if any(word in key for word in ("功效", "功能", "主治", "藥效", "药效")):
        return "efficacy"
    if any(word in key for word in ("免責", "免责", "注意")):
        return "precautions"
    if any(word in key for word in ("儲存", "储存", "保存")):
        return "storage"
    return ""


def meaningful(key: str, value: str) -> str:
    text = plain(value)
    if key == "efficacy" and not re.search(r"[。；;]", text) and len(text) <= 24:
        return ""
    return text


def sections_from(pairs: dict[str, str]) -> dict[str, str]:
    sections: dict[str, str] = {}
    for label, value in pairs.items():
        key = section_key(label)
        text = meaningful(key, value)
        if key and text:
            sections[key] = text
    return sections


def parse_html(body: str, url: str) -> dict | None:
    main = slice_between(body, 'class="product-info-main"', 'class="product info detailed"')
    if not main:
        return None
    title_match = re.search(r'<h1[^>]*>\s*<span[^>]*>\s*(.*?)\s*</span>', main, re.DOTALL)
    title = plain(title_match.group(1)) if title_match else ""
    brand_match = re.search(r'<div class="brand">\s*<small[^>]*>\s*<b>(.*?)</b>', main, re.DOTALL)
    brand = plain(brand_match.group(1)) if brand_match else ""
    herbs = [plain(item) for item in re.findall(r'<div class="name">(.*?)</div>', main, re.DOTALL)]
    herbs = [item for item in herbs if item]
    detail = slice_between(body, 'id="description"', 'class="block related')
    pairs = table_pairs(detail or "")
    numbers = [item.upper() for item in HKC_RE.findall(detail or "")]
    if not numbers:
        start = body.find('class="product-info-main"')
        window = body[start : start + 80000] if start >= 0 else ""
        reg = re.search(r'"hk_reg_number"\s*:\s*"(HKC-\d{5})"', window, re.I)
        if reg:
            numbers = [reg.group(1).upper()]
    pack_size = cell_after(main, "pack-size")
    if not pack_size:
        packed = re.search(r'"packsize"\s*:\s*"(.*?)"', body[body.find('class="product-info-main"') :][:80000])
        if packed:
            try:
                pack_size = json.loads(f'"{packed.group(1)}"')
            except json.JSONDecodeError:
                pack_size = plain(packed.group(1))
    return {
        "url": url,
        "title": title,
        "brand": brand,
        "herbs": herbs,
        "hkc": numbers[:1],
        "packSize": pack_size,
        "sections": sections_from(pairs),
        "images": images_from(body),
    }


def parse_product(url: str) -> dict | None:
    return parse_html(fetch(url), url)


def normalize_unit(unit: str) -> str:
    token = unit.lower()
    if token in {"ml", "毫升"}:
        return "毫升"
    if token in {"g", "克"}:
        return "克"
    if token in {"粒", "膠囊", "胶囊"}:
        return "粒"
    if token in {"片"}:
        return "片"
    if token in {"包"}:
        return "包"
    if token == "瓶":
        return "瓶"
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


def choose_packing(packings: list[dict], size_text: str, title: str = "") -> int | None:
    if "小包裝" in (title or ""):
        bags = []
        for index, packing in enumerate(packings):
            description = ((packing or {}).get("description") or {}).get("zh") or ""
            if "包" in description and "瓶" not in description:
                bags.append(index)
        if len(bags) == 1:
            return bags[0]
    wanted = [pair for pair in quantities(size_text) if pair[1] != "瓶"]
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


def herb_tokens(herbs: list[str]) -> list[str]:
    tokens = []
    for herb in herbs:
        token = compact(herb)
        if len(token) >= 2 and token not in tokens:
            tokens.append(token)
    return tokens


def official_tokens(ingredients: str) -> list[str]:
    tokens = []
    for part in re.split(r"[，,、;；]", ingredients or ""):
        token = compact(part)
        if len(token) >= 2 and token not in tokens:
            tokens.append(token)
    return tokens


def herb_scores(herbs: list[str], ingredients: str) -> tuple[float, float]:
    shop = herb_tokens(herbs)
    if not shop:
        return 0, 0
    official = official_tokens(ingredients)
    haystack = official or [compact(ingredients)]
    found = sum(1 for herb in shop if any(herb in item or item in herb for item in haystack if item))
    shop_ratio = found / len(shop)
    official_ratio = found / len(official) if official else 0
    return shop_ratio, official_ratio


def shop_title(title: str) -> str:
    text = title or ""
    for prefix in ("小包裝--", "小包裝-", "大包裝--", "大包裝-"):
        if text.startswith(prefix):
            return text[len(prefix) :]
    return text


def name_rank(shop_name: str, official_name: str) -> int:
    shop = compact(shop_title(shop_name))
    official = compact(official_name)
    if not shop or not official:
        return 0
    if shop == official:
        return 3
    if len(shop) >= 4 and (shop in official or official in shop):
        shorter = min(len(shop), len(official))
        longer = max(len(shop), len(official))
        if shorter / longer >= 0.6:
            return 2
    return 0


def retail_text(value: str, key: str = "") -> dict | None:
    cleaned = meaningful(key, value)
    if not cleaned:
        return None
    return {
        "zh": cleaned,
        "en": None,
        "sc": to_simplified(cleaned, "zh-cn"),
        "source": SOURCE,
    }


def cosmos_write(col, operation):
    for attempt in range(6):
        try:
            return operation()
        except PyMongoError as exc:
            if "16500" not in str(exc) and "429" not in str(exc):
                raise
            time.sleep(1 + attempt)
    raise RuntimeError("Cosmos rejected the write")


PRODUCT_FIELDS = {
    "pcmNo": 1,
    "display.name.zh": 1,
    "display.trademark.zh": 1,
    "display.regHolder.zh": 1,
    "display.ingredients.zh": 1,
    "display.packings": 1,
    "display.efficacy": 1,
    "display.precautions": 1,
    "display.storage": 1,
}


def brand_key(brand: str) -> str:
    return compact(brand).upper()


def brand_allowed(brand: str) -> bool:
    key = brand_key(brand)
    if "海天堂" in (brand or "") or "HOITINTONG" in key:
        return False
    allowed = {brand_key(item) for item in ALLOWED_BRANDS}
    allowed.update({"HOITIN", "SINFUNG", "SINFUNG"})
    return key in allowed


def load_products(col, hkc_numbers: list[str]) -> tuple[dict, list[dict]]:
    brand_products = list(
        col.find(
            {
                "$or": [
                    {"display.trademark.zh": {"$in": BRAND_TRADEMARKS}},
                    {"display.regHolder.zh": {"$regex": "海天濃縮|海豐"}},
                ]
            },
            PRODUCT_FIELDS,
        )
    )
    brand_products = [
        doc
        for doc in brand_products
        if "海天堂" not in display_zh(doc, "trademark") and "海天堂" not in display_zh(doc, "regHolder")
    ]
    by_pcm = {doc.get("pcmNo"): doc for doc in brand_products}
    missing = [number for number in dict.fromkeys(hkc_numbers) if number not in by_pcm]
    if missing:
        for doc in col.find({"pcmNo": {"$in": missing}}, PRODUCT_FIELDS):
            by_pcm[doc.get("pcmNo")] = doc
    return by_pcm, brand_products


def display_zh(doc: dict, key: str) -> str:
    return (((doc.get("display") or {}).get(key) or {}).get("zh")) or ""


def match_item(item: dict, by_pcm: dict, brand_products: list[dict]) -> dict:
    base = {
        "title": item["title"],
        "brand": item["brand"],
        "url": item["url"],
        "hkc": item["hkc"],
        "herbs": item["herbs"],
        "packSize": item["packSize"],
        "sections": item["sections"],
        "images": item["images"],
    }
    if not brand_allowed(item["brand"]):
        return {**base, "status": "other_brand"}

    chosen = None
    how = ""
    if item["hkc"]:
        chosen = by_pcm.get(item["hkc"][0])
        how = "hkc" if chosen else ""
    if chosen is None:
        ranked = []
        for doc in brand_products:
            official = display_zh(doc, "name")
            ingredients = display_zh(doc, "ingredients")
            rank = name_rank(item["title"], official)
            shop_ratio, official_ratio = herb_scores(item["herbs"], ingredients)
            ingredient_hit = (
                rank == 0
                and shop_ratio == 1
                and official_ratio >= 0.75
                and len(herb_tokens(item["herbs"])) >= 4
            )
            close_name = rank == 2 and shop_ratio >= 0.8 and official_ratio >= 0.75
            if rank == 3 or close_name or ingredient_hit:
                ranked.append((rank, shop_ratio, official_ratio, doc))
        if ranked:
            ranked.sort(key=lambda row: (row[0], row[1], row[2]), reverse=True)
            top = ranked[0]
            tied = [
                row
                for row in ranked
                if row[0] == top[0] and abs(row[1] - top[1]) < 0.001 and abs(row[2] - top[2]) < 0.001
            ]
            unique_ids = {row[3]["pcmNo"] for row in tied}
            if len(unique_ids) == 1:
                chosen = top[3]
                how = "name" if top[0] else "ingredients"
            else:
                return {**base, "status": "ambiguous", "candidates": sorted(unique_ids)}
    if chosen is None:
        return {**base, "status": "unmatched"}

    packings = (chosen.get("display") or {}).get("packings") or []
    index = choose_packing(packings, item["packSize"], item["title"])
    description = ""
    if index is not None and index < len(packings):
        description = ((packings[index].get("description") or {}).get("zh")) or ""
    return {
        **base,
        "pcmNo": chosen["pcmNo"],
        "official": display_zh(chosen, "name"),
        "trademark": display_zh(chosen, "trademark"),
        "holder": display_zh(chosen, "regHolder"),
        "match": how,
        "packingIndex": index,
        "packing": description,
        "status": "matched",
    }


def apply_matches(col, rows: list[dict]) -> None:
    updated = 0
    ordered = sorted(
        (row for row in rows if row.get("status") == "matched"),
        key=lambda row: (
            row.get("packingIndex") is not None,
            row.get("packSize") not in (None, "", "--"),
        ),
    )
    for row in ordered:
        pcm_no = row["pcmNo"]
        doc = col.find_one(
            {"pcmNo": pcm_no},
            {
                "display.packings": 1,
                "display.efficacy": 1,
                "display.precautions": 1,
                "display.storage": 1,
            },
        )
        if not doc:
            row["status"] = "missing"
            continue
        display = doc.get("display") or {}
        fields = {"retail.hoitin": {"name": row["title"], "url": row["url"], "brand": row["brand"]}}
        for key in ("efficacy", "precautions", "storage"):
            block = retail_text(row["sections"].get(key, ""), key)
            if not block:
                continue
            current = display.get(key) or {}
            if current.get("zh") and current.get("source") not in (None, "", SOURCE):
                continue
            fields[f"display.{key}"] = block
        images = [{"url": url, "source": SOURCE, "caption": None} for url in row["images"]]
        index = row.get("packingIndex")
        packings = display.get("packings") or []
        if images and index is not None and 0 <= index < len(packings):
            current_images = packings[index].get("images")
            occupied = isinstance(current_images, list) and any(
                image.get("source") not in (None, "", SOURCE) for image in current_images if isinstance(image, dict)
            )
            if not occupied:
                fields[f"display.packings.{index}.images"] = images
        cosmos_write(
            col,
            lambda pcm_no=pcm_no, fields=fields: col.update_one({"pcmNo": pcm_no}, {"$set": fields}),
        )
        updated += 1
        time.sleep(0.12)
    print(f"updated {updated}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--max-products", type=int, default=0)
    parser.add_argument("--from-parsed", action="store_true")
    args = parser.parse_args()
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

    if args.from_parsed:
        parsed = json.loads(PARSED_PATH.read_text(encoding="utf-8"))
        print(f"loaded {len(parsed)}", flush=True)
    else:
        urls = list_product_urls()
        if args.max_products:
            urls = urls[: args.max_products]
        print(f"products {len(urls)}", flush=True)

        parsed = []
        for index, url in enumerate(urls, start=1):
            try:
                item = parse_product(url)
            except Exception as exc:
                print(f"fail {url} {exc}", flush=True)
                time.sleep(PAUSE)
                continue
            if item:
                parsed.append(item)
                if index % 25 == 0:
                    print(f"{index}/{len(urls)} {item['brand']} {item['hkc'] or '-'} {item['title']}", flush=True)
                    PARSED_PATH.write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")
            time.sleep(PAUSE)
        PARSED_PATH.write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")

    client = MongoClient(URI, tls=True)
    col = client[DB_NAME][COLLECTION]
    hkc_numbers = [item["hkc"][0] for item in parsed if item.get("hkc")]
    by_pcm, brand_products = load_products(col, hkc_numbers)
    print(f"registry {len(by_pcm)} brand records {len(brand_products)}", flush=True)
    rows = [match_item(item, by_pcm, brand_products) for item in parsed if brand_allowed(item["brand"])]
    skipped_names = {}
    for item in parsed:
        if brand_allowed(item["brand"]):
            continue
        skipped_names[item["brand"]] = skipped_names.get(item["brand"], 0) + 1
    skipped = sum(skipped_names.values())
    print(f"other brands {skipped_names}", flush=True)
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    REPORT_PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"kept {len(rows)} skipped_brand {skipped} {counts}", flush=True)
    print(f"report {REPORT_PATH.name}", flush=True)
    if args.apply:
        apply_matches(col, rows)
    client.close()


if __name__ == "__main__":
    main()
