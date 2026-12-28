"""
Crawl the whole Mannings catalog and attach shop text and images.

A product is kept when the page contains an HKC number that exists in the
database. The shop title is not required to match the registered name.
Official registry fields are not changed. Efficacy, disclaimer, and storage
are stored with source "mannings" so the site can label them as provided
by Mannings. When several shop items share one HKC number, the one whose
title also matches the registered name is preferred.

Usage:
  python import_mannings.py
  python import_mannings.py --max-pages 2
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import time
import urllib.error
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

GRAPHQL_URL = "https://mcprod.mannings.com.hk/graphql"
PAGE_SIZE = 20
PAUSE_SECONDS = 0.6
LOG_PATH = Path(__file__).resolve().parent / "_mannings_log.txt"

HKC_RE = re.compile(r"HKC-\d{5}", re.IGNORECASE)
# These pages say the product is registered, but do not print the number.
MANUAL_HKC = {
    "584821": "HKC-05019",
    "164020": "HKC-02407",
}
TAG_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"[\s\u3000,，.。/／\\|:：;；\-—_()（）\[\]【】'\"“”]+")
# Shop titles and the registry sometimes use different forms of the same character.
VARIANT_MAP = str.maketrans({"陀": "佗", "託": "托", "羣": "群", "峯": "峰", "裏": "裡", "祕": "秘", "衞": "衛", "著": "着", "薑": "姜"})

PRODUCTS_QUERY = """
query ($page: Int!) {
  products(
    filter: { price: { from: "0", to: "999999" } }
    sort: { sku: ASC }
    pageSize: 20
    currentPage: $page
  ) {
    total_count
    items {
      sku
      name
      url_key
      description { html }
      short_description { html }
      benefits
      disclaimers
      storage
    }
  }
}
"""

IMAGES_QUERY = """
query ($sku: String!) {
  products(filter: { sku: { eq: $sku } }) {
    items { media_gallery { url } }
  }
}
"""


def log(message: str) -> None:
    print(message)
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def graphql(query: str, variables: dict) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode()
    last_error: Exception | None = None
    for attempt in range(6):
        req = urllib.request.Request(
            GRAPHQL_URL,
            data=body,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "HK-CPM-FYP/0.1 (student project)",
                "Store": "zh_HK",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                return json.loads(response.read().decode())
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code not in (429, 500, 503):
                raise
            time.sleep(2 + attempt * 2)
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            time.sleep(2 + attempt * 2)
    raise RuntimeError(f"Mannings request failed: {last_error}")


def plain(value: str | None) -> str:
    text = value or ""
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = TAG_RE.sub("", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def compact(value: str | None) -> str:
    return SPACE_RE.sub("", plain(value)).casefold()


def fold(value: str | None) -> str:
    return compact(value).translate(VARIANT_MAP)


def product_page(url_key: str | None, sku: str) -> str:
    if url_key:
        return "https://www.mannings.com.hk/zh-hant/" + url_key.lstrip("/")
    return f"https://www.mannings.com.hk/zh-hant/p/{sku}"


def hkc_numbers(*parts: str | None) -> set[str]:
    found: set[str] = set()
    for part in parts:
        for match in HKC_RE.finditer(part or ""):
            found.add(match.group(0).upper())
    return found


def names_match(shop_name: str, official: dict) -> bool:
    shop = fold(shop_name)
    if not shop:
        return False
    zh = fold(official.get("name_zh"))
    en = fold(official.get("name_en"))
    trademark = fold(official.get("tm_zh")) or fold(official.get("tm_en"))
    if zh and zh in shop:
        # One- and two-character registry names also need the trademark in the shop title.
        if len(zh) < 3 and not (trademark and len(trademark) >= 2 and trademark in shop):
            return False
        return True
    if en and len(en) >= 6 and en in shop:
        return True
    return False


def match_score(shop_name: str, official: dict, benefits: str, disclaimer: str, storage: str) -> int:
    shop = fold(shop_name)
    score = 0
    zh = fold(official.get("name_zh"))
    trademark = fold(official.get("tm_zh"))
    if zh and zh in shop:
        score += min(len(zh), 40)
    if trademark and trademark in shop:
        score += 8
    if benefits:
        score += 3
    if disclaimer:
        score += 1
    if storage:
        score += 1
    return score


CONTRAINDICATION_RE = re.compile(r"[【\[]\s*禁忌症\s*[】\]]\s*")


def split_disclaimer(value: str | None) -> tuple[str, str]:
    """Move a 【禁忌症】 section out of the shop disclaimer."""
    text = plain(value)
    if not text:
        return "", ""
    parts = CONTRAINDICATION_RE.split(text)
    if len(parts) == 1:
        return text, ""
    disclaimer = parts[0].strip()
    contraindication = "\n".join(part.strip() for part in parts[1:] if part.strip())
    return disclaimer, contraindication


def retail_text(value: str | None) -> dict | None:
    cleaned = plain(value)
    if not cleaned:
        return None
    return {
        "zh": cleaned,
        "en": None,
        "sc": to_simplified(cleaned, "zh-cn"),
        "source": "mannings",
    }


def load_official(col) -> dict[str, dict]:
    official: dict[str, dict] = {}
    cursor = col.find(
        {},
        {
            "pcmNo": 1,
            "display.name.zh": 1,
            "display.name.en": 1,
            "display.trademark.zh": 1,
            "display.trademark.en": 1,
        },
    )
    for doc in cursor:
        pcm_no = doc.get("pcmNo")
        if not pcm_no:
            continue
        name = (doc.get("display") or {}).get("name") or {}
        trademark = (doc.get("display") or {}).get("trademark") or {}
        official[pcm_no] = {
            "name_zh": name.get("zh") or "",
            "name_en": name.get("en") or "",
            "tm_zh": trademark.get("zh") or "",
            "tm_en": trademark.get("en") or "",
        }
    return official


def product_images(sku: str) -> list[str]:
    payload = graphql(IMAGES_QUERY, {"sku": sku})
    if payload.get("errors"):
        log(f"images skipped for {sku}")
        return []
    items = ((payload.get("data") or {}).get("products") or {}).get("items") or []
    if not items:
        return []
    urls = []
    for image in items[0].get("media_gallery") or []:
        url = (image or {}).get("url")
        if url and url not in urls:
            urls.append(url)
    return urls


def collect_matches(official: dict[str, dict], max_pages: int | None) -> dict[str, dict]:
    found: dict[str, dict] = {}
    hkc_seen = 0
    name_rejected = 0
    page = 1
    total = None

    while True:
        if max_pages is not None and page > max_pages:
            break
        payload = graphql(PRODUCTS_QUERY, {"page": page})
        if payload.get("errors") and not (payload.get("data") or {}).get("products"):
            raise RuntimeError(payload["errors"][0].get("message", "GraphQL error"))
        products = payload["data"]["products"]
        total = products["total_count"]
        items = products["items"] or []
        if not items:
            break

        for item in items:
            sku = item.get("sku") or ""
            shop_name = item.get("name") or ""
            description = ((item.get("description") or {}).get("html")) or ""
            short = ((item.get("short_description") or {}).get("html")) or ""
            benefits = item.get("benefits") or ""
            numbers = hkc_numbers(description, short, benefits, shop_name)
            manual = MANUAL_HKC.get(sku)
            if manual:
                numbers.add(manual)
            if not numbers:
                continue
            hkc_seen += len(numbers)
            source = product_page(item.get("url_key"), sku)
            disclaimer = plain(item.get("disclaimers"))
            storage = plain(item.get("storage"))
            efficacy = plain(benefits)
            for pcm_no in numbers:
                record = official.get(pcm_no)
                if not record:
                    continue
                score = match_score(shop_name, record, efficacy, disclaimer, storage)
                if not names_match(shop_name, record):
                    name_rejected += 1
                    log(f"HKC matched, name differs {pcm_no} shop={shop_name} official={record.get('name_zh')}")
                candidate = {
                    "sku": sku,
                    "name": shop_name,
                    "source": source,
                    "efficacy": efficacy,
                    "disclaimer": disclaimer,
                    "storage": storage,
                    "score": score,
                }
                current = found.get(pcm_no)
                if current is None or candidate["score"] > current["score"]:
                    found[pcm_no] = candidate

        pages = (total + PAGE_SIZE - 1) // PAGE_SIZE
        log(f"page {page}/{pages} scanned, matched {len(found)}")
        if page * PAGE_SIZE >= total:
            break
        page += 1
        time.sleep(PAUSE_SECONDS)

    log(f"HKC mentions {hkc_seen}, name rejected {name_rejected}, kept {len(found)}")
    return found


def attach_images(found: dict[str, dict]) -> None:
    for index, (pcm_no, payload) in enumerate(found.items(), start=1):
        urls = product_images(payload["sku"])
        payload["images"] = [
            {"url": url, "source": payload["source"], "caption": None} for url in urls
        ]
        log(f"images {index}/{len(found)} {pcm_no} {len(urls)}")
        time.sleep(0.35)


def cosmos_write(col, operation):
    for attempt in range(6):
        try:
            return operation()
        except PyMongoError as exc:
            if "16500" not in str(exc) and "429" not in str(exc):
                raise
            time.sleep(1 + attempt)
    raise RuntimeError("Cosmos rejected the write")


def save_matches(col, found: dict[str, dict]) -> None:
    cleared = cosmos_write(
        col,
        lambda: col.update_many(
            {"retail.mannings.sku": {"$exists": True}},
            {
                "$unset": {
                    "display.images": "",
                    "display.efficacy": "",
                    "display.contraindications": "",
                    "display.precautions": "",
                    "display.storage": "",
                    "retail.mannings": "",
                }
            },
        ),
    )
    log(f"cleared previous Mannings rows {cleared.modified_count}")

    updated = 0
    for pcm_no, payload in found.items():
        existing = col.find_one({"pcmNo": pcm_no}, {"display.packings.images": 1})
        packings = ((existing or {}).get("display") or {}).get("packings") or []
        image_field = "display.images"
        for index, packing in enumerate(packings):
            if isinstance((packing or {}).get("images"), list) and packing["images"]:
                image_field = f"display.packings.{index}.images"
                break
        fields = {
            image_field: payload["images"],
            "retail.mannings": {
                "sku": payload["sku"],
                "name": payload["name"],
                "url": payload["source"],
            },
        }
        efficacy = retail_text(payload["efficacy"])
        disclaimer_text, contraindication_text = split_disclaimer(payload["disclaimer"])
        disclaimer = retail_text(disclaimer_text)
        contraindication = retail_text(contraindication_text)
        storage = retail_text(payload["storage"])
        if efficacy:
            fields["display.efficacy"] = efficacy
        if contraindication:
            fields["display.contraindications"] = contraindication
        if disclaimer:
            fields["display.precautions"] = disclaimer
        if storage:
            fields["display.storage"] = storage

        result = cosmos_write(
            col,
            lambda pcm_no=pcm_no, fields=fields: col.update_one({"pcmNo": pcm_no}, {"$set": fields}),
        )
        if result.matched_count:
            updated += 1
            log(f"updated {pcm_no} {payload['name']}")
        else:
            log(f"missing in database {pcm_no}")
        time.sleep(0.15)
    log(f"Updated {updated}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-pages", type=int, default=0, help="0 means the whole catalog.")
    args = parser.parse_args()
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

    LOG_PATH.write_text("", encoding="utf-8")
    client = MongoClient(URI, tls=True)
    col = client[DB_NAME][COLLECTION]
    official = load_official(col)
    log(f"official records {len(official)}")
    found = collect_matches(official, args.max_pages or None)
    attach_images(found)
    save_matches(col, found)
    client.close()
    log("DONE")


if __name__ == "__main__":
    main()
