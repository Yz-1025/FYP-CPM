"""
Crawl the Hin Sang (衍生) official shop and attach photos and shared text.

Product pages that print an HKC number are matched to the registry record.
Photos go on the packing whose size is stated on the page (60粒, 50ml, ...).
Efficacy, contraindications, disclaimer, and storage are stored once and
shown on every packing. Official name, trademark, ingredients, holder,
dosage, and packing text are left unchanged.

Usage:
  python import_hinsang.py
  python import_hinsang.py --apply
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
from urllib.parse import quote, urlsplit, urlunsplit

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from zhconv import convert as to_simplified

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")

BASE = "https://www.hinsang.com.hk"
LIST_URL = BASE + "/zh-hant/products?page={page}&limit=72"
HEADERS = {"User-Agent": "Mozilla/5.0"}
PAUSE = 0.35
REPORT_PATH = Path(__file__).resolve().parent / "_hinsang_report.json"

HKC_RE = re.compile(r"HKC-\d{5}", re.IGNORECASE)
PRODUCT_HREF_RE = re.compile(r'href="(https://www\.hinsang\.com\.hk)?(/zh-hant)?/products/([^"#?]+)"')
CATEGORY_HREF_RE = re.compile(r'href="(?:https://www\.hinsang\.com\.hk)?(/zh-hant/categories/[^"#?]+)"')
TAG_RE = re.compile(r"<[^>]+>")
LD_RE = re.compile(
    r'<script type="application/ld\+json">(.*?)</script>',
    re.IGNORECASE | re.DOTALL,
)
RICH_RE = re.compile(
    r"START SHOPLINE RICH CONTENT(.*?)END SHOPLINE RICH CONTENT",
    re.DOTALL,
)
IMG_RE = re.compile(
    r"https://img\.shoplineapp\.com/media/image_clips/[a-z0-9]+/original\.(?:png|jpe?g|webp)(?:\?[^\"'\s]*)?",
    re.IGNORECASE,
)

HEADINGS = {
    "功能": "efficacy",
    "功效": "efficacy",
    "藥效": "efficacy",
    "药效": "efficacy",
    "禁忌症": "contraindications",
    "禁忌": "contraindications",
    "免責聲明": "precautions",
    "免責": "precautions",
    "免责声明": "precautions",
    "注意事項": "precautions",
    "注意事项": "precautions",
    "儲存方式": "storage",
    "儲存": "storage",
    "保存方法": "storage",
    "保存": "storage",
    "主治": "efficacy",
}
SKIP_HEADINGS = {
    "有效成份",
    "成份",
    "成分",
    "使用方法",
    "用法",
    "用法用量",
    "中成藥註冊編號",
    "註冊編號",
    "規格",
    "主要成份",
    "主要成分",
    "成份",
    "成分",
    "用法與用量",
    "用法与用量",
    "用法用量",
    "用法及分量",
}

UNIT_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(毫升|ml|mL|ML|克|(?<![包])g|粒|片|膠囊|胶囊|瓶|包|包裝|包装|capsules?|tablets?)",
    re.IGNORECASE,
)


def fetch(url: str) -> str:
    parts = urlsplit(url)
    safe = urlunsplit((parts.scheme, parts.netloc, quote(parts.path, safe="/%"), parts.query, ""))
    request = urllib.request.Request(safe, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read().decode("utf-8", "replace")


def plain(value: str) -> str:
    text = TAG_RE.sub("", value or "")
    text = html_lib.unescape(text).replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip(" \n。.")


def retail_text(value: str) -> dict | None:
    cleaned = plain(value)
    if not cleaned:
        return None
    return {
        "zh": cleaned,
        "en": None,
        "sc": to_simplified(cleaned, "zh-cn"),
        "source": "hinsang",
    }


def add_product_links(body: str, seen: list[str], known: set[str]) -> int:
    found = 0
    for match in PRODUCT_HREF_RE.finditer(body):
        slug = match.group(3)
        if not slug or slug == "products":
            continue
        url = f"{BASE}/zh-hant/products/{slug}"
        if url in known:
            continue
        known.add(url)
        seen.append(url)
        found += 1
    return found


def list_product_urls() -> list[str]:
    seen: list[str] = []
    known: set[str] = set()
    categories: list[str] = []
    page = 1
    while page <= 30:
        body = fetch(LIST_URL.format(page=page))
        if page == 1:
            categories = list(dict.fromkeys(CATEGORY_HREF_RE.findall(body)))
        found = add_product_links(body, seen, known)
        print(f"list page {page}: {found} new", flush=True)
        if found == 0 or f"page={page + 1}" not in body:
            break
        page += 1
        time.sleep(PAUSE)
    for path in categories:
        body = fetch(BASE + path)
        found = add_product_links(body, seen, known)
        print(f"category {path}: {found} new", flush=True)
        time.sleep(PAUSE)
    return seen


def text_lines(chunk: str) -> list[str]:
    text = re.sub(r"<br\s*/?>", "\n", chunk, flags=re.IGNORECASE)
    text = re.sub(r"</(?:p|div|h[1-6]|li|tr)>", "\n", text, flags=re.IGNORECASE)
    text = TAG_RE.sub("", text)
    text = html_lib.unescape(text).replace("\xa0", " ")
    lines = []
    for line in text.splitlines():
        cleaned = re.sub(r"[\u200b\ufeff]", "", line)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if cleaned:
            lines.append(cleaned)
    return lines


def heading_of(line: str) -> str | None:
    token = re.sub(r"[：:\s]", "", line)
    if token in HEADINGS:
        return HEADINGS[token]
    if token in SKIP_HEADINGS:
        return "skip"
    for skip in sorted(SKIP_HEADINGS, key=len, reverse=True):
        if token.startswith(skip):
            return "skip"
    return None


def sections_from(body: str) -> dict[str, str]:
    rich = RICH_RE.search(body)
    chunk = rich.group(1) if rich else ""
    sections: dict[str, list[str]] = {}
    current = None
    for line in text_lines(chunk):
        inline = re.match(
            r"^(功能|功效|藥效|药效|禁忌症|禁忌|免責聲明|免責|免责声明|注意事項|注意事项|儲存方式|儲存|保存方法|保存)\s*[：:]\s*(.+)$",
            line,
        )
        if inline:
            current = HEADINGS[inline.group(1)]
            sections.setdefault(current, []).append(inline.group(2).strip())
            continue
        key = heading_of(line)
        if key:
            current = None if key == "skip" else key
            if current:
                sections.setdefault(current, [])
            continue
        if re.fullmatch(r"HKC-\d{5}", line, re.IGNORECASE):
            continue
        if current:
            sections[current].append(line)
    return {key: "\n".join(parts) for key, parts in sections.items() if parts}


def images_from(body: str) -> list[str]:
    urls = []
    for match in LD_RE.finditer(body):
        try:
            data = json.loads(html_lib.unescape(match.group(1)))
        except json.JSONDecodeError:
            continue
        if data.get("@type") != "Product":
            continue
        raw = data.get("image") or []
        if isinstance(raw, str):
            raw = [raw]
        for url in raw:
            if isinstance(url, str) and url.startswith("http") and url not in urls:
                urls.append(url.split("?")[0])
    if urls:
        return urls
    for match in IMG_RE.finditer(body):
        url = html_lib.unescape(match.group(0)).split("?")[0]
        if url not in urls:
            urls.append(url)
    return urls


def title_from(body: str) -> str:
    match = re.search(r'<h1 class="Product-title">\s*(.*?)\s*</h1>', body, re.DOTALL)
    return plain(match.group(1)) if match else ""


def normalize_unit(unit: str) -> str:
    token = unit.lower()
    if token in {"ml", "毫升"}:
        return "毫升"
    if token in {"g", "克"}:
        return "克"
    if token in {"粒", "膠囊", "胶囊", "capsule", "capsules"}:
        return "粒"
    if token in {"片", "tablet", "tablets"}:
        return "片"
    if token in {"包", "包裝", "包装"}:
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
        unit = normalize_unit(match.group(2))
        pair = (number, unit)
        if pair not in found:
            found.append(pair)
    return found


def choose_packing(packings: list[dict], title: str) -> int | None:
    wanted = quantities(title)
    if not wanted:
        return 0 if len(packings) == 1 else None
    hits = []
    for index, packing in enumerate(packings):
        description = ((packing or {}).get("description") or {}).get("zh") or ""
        have = quantities(description)
        if all(pair in have for pair in wanted):
            extra = len(have) - len(wanted)
            hits.append((extra, index))
    if not hits:
        return 0 if len(packings) == 1 else None
    hits.sort()
    best_extra = hits[0][0]
    best = [index for extra, index in hits if extra == best_extra]
    if len(best) == 1:
        return best[0]
    return best[0]


def parse_product(url: str) -> dict | None:
    body = fetch(url)
    numbers = {item.upper() for item in HKC_RE.findall(body)}
    if not numbers:
        return None
    title = title_from(body)
    return {
        "url": url,
        "title": title,
        "hkc": sorted(numbers),
        "sections": sections_from(body),
        "images": images_from(body),
        "quantities": quantities(title),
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


def apply_matches(col, rows: list[dict]) -> None:
    updated = 0
    for row in rows:
        if row.get("status") != "matched":
            continue
        pcm_no = row["pcmNo"]
        doc = col.find_one({"pcmNo": pcm_no}, {"display.packings": 1})
        if not doc:
            row["status"] = "missing"
            continue
        packings = (doc.get("display") or {}).get("packings") or []
        fields = {
            "retail.hinsang": {
                "name": row["title"],
                "url": row["url"],
            }
        }
        for key in ("efficacy", "contraindications", "precautions", "storage"):
            block = retail_text(row["sections"].get(key, ""))
            if block:
                fields[f"display.{key}"] = block
        images = [{"url": url, "source": "hinsang", "caption": None} for url in row["images"]]
        index = row.get("packingIndex")
        if images and index is not None and 0 <= index < len(packings):
            fields[f"display.packings.{index}.images"] = images
        cosmos_write(
            col,
            lambda pcm_no=pcm_no, fields=fields: col.update_one({"pcmNo": pcm_no}, {"$set": fields}),
        )
        updated += 1
        time.sleep(0.15)
    print(f"updated {updated}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--max-products", type=int, default=0)
    args = parser.parse_args()

    urls = list_product_urls()
    if args.max_products:
        urls = urls[: args.max_products]
    parsed = []
    for index, url in enumerate(urls, start=1):
        try:
            item = parse_product(url)
        except Exception as exc:
            print(f"fail {url} {exc}", flush=True)
            continue
        if item:
            parsed.append(item)
            print(f"{index}/{len(urls)} {item['hkc']} {item['title']}", flush=True)
        elif index % 10 == 0:
            print(f"{index}/{len(urls)} no hkc", flush=True)
        time.sleep(PAUSE)

    rows = []
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")
    client = MongoClient(URI, tls=True)
    col = client[DB_NAME][COLLECTION]
    for item in parsed:
        for pcm_no in item["hkc"]:
            doc = col.find_one(
                {"pcmNo": pcm_no},
                {"display.name.zh": 1, "display.packings.description.zh": 1, "display.trademark.zh": 1},
            )
            if not doc:
                rows.append({**item, "pcmNo": pcm_no, "status": "not_in_db"})
                continue
            packings = (doc.get("display") or {}).get("packings") or []
            index = choose_packing(packings, item["title"])
            description = ""
            if index is not None and index < len(packings):
                description = ((packings[index].get("description") or {}).get("zh")) or ""
            rows.append(
                {
                    "pcmNo": pcm_no,
                    "official": ((doc.get("display") or {}).get("name") or {}).get("zh"),
                    "title": item["title"],
                    "url": item["url"],
                    "sections": item["sections"],
                    "images": item["images"],
                    "quantities": item["quantities"],
                    "packingIndex": index,
                    "packing": description,
                    "packings": [
                        ((packing.get("description") or {}).get("zh")) or "" for packing in packings
                    ],
                    "packingCount": len(packings),
                    "status": "matched",
                }
            )
    REPORT_PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"report {len(rows)} rows -> {REPORT_PATH.name}", flush=True)
    if args.apply:
        apply_matches(col, rows)
    client.close()


if __name__ == "__main__":
    main()
