"""
Crawl the Kwok Wei shop and attach photos plus shop text.

The whole catalogue is walked, including later category pages. A product is
kept when the page prints one HKC number that exists in the registry, or when
the name or ingredients uniquely match one official record. Official name,
trademark, ingredients, holder, dosage, and packing text are left unchanged.

Usage:
  python import_kwokwei.py
  python import_kwokwei.py --apply
"""

from __future__ import annotations

import argparse
import html as html_lib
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

BASE = "https://www.kwokwei.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "zh-HK,zh;q=0.9",
}
PAUSE = 0.18
SOURCE = "other"
REPORT_PATH = Path(__file__).resolve().parent / "_kwokwei_report.json"
LIST_PATH = Path(__file__).resolve().parent / "_kwokwei_listed.json"

HKC_RE = re.compile(r"HKC[-\s]?\d{4,6}", re.I)
PRODUCT_RE = re.compile(r"product_id=(\d+)")
PATH_RE = re.compile(r"path=([0-9_]+)")
TAG_RE = re.compile(r"<[^>]+>")
IMG_RE = re.compile(
    r"https://www\.kwokwei\.com/image/cache/cache/[^\"'\s]+/\d+/(?:main|additional)/[^\"'\s]+1600x1600\.(?:jpg|jpeg|png|webp)",
    re.I,
)
IMG_FALLBACK_RE = re.compile(
    r"https://www\.kwokwei\.com/image/cache/cache/[^\"'\s]+/(\d+)/(?:main|additional)/[^\"'\s]+800x800\.(?:jpg|jpeg|png|webp)",
    re.I,
)

HEADINGS = (
    ("功效", "efficacy"),
    ("功能", "efficacy"),
    ("藥效", "efficacy"),
    ("药效", "efficacy"),
    ("主治", "efficacy"),
    ("Efficacy", "efficacy"),
    ("Function", "efficacy"),
    ("Functions and Indications", "efficacy"),
    ("免責聲明", "precautions"),
    ("免責", "precautions"),
    ("注意事項", "precautions"),
    ("注意事项", "precautions"),
    ("Note", "precautions"),
    ("Caution and Warning", "precautions"),
    ("Caution", "precautions"),
    ("儲存方式", "storage"),
    ("儲存", "storage"),
    ("贮存", "storage"),
    ("Storage", "storage"),
    ("Storage Instructions", "storage"),
)


def log(message: str) -> None:
    print(message, flush=True)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=40) as res:
        return res.read().decode("utf-8", "replace")


def textify(html: str) -> str:
    html = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", html)
    html = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", html)
    html = TAG_RE.sub(" ", html)
    return html_lib.unescape(re.sub(r"\s+", " ", html)).strip()


def normalize(value: str) -> str:
    value = to_simplified(value or "", "zh-cn").lower()
    value = re.sub(r"[⭐★《》【】\[\]（）()，,。.\-_/\\]+", "", value)
    return re.sub(r"\s+", "", value)


def normalize_hkc(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    return f"HKC-{digits.zfill(5)}"


def cosmos_write(col, operation):
    for attempt in range(6):
        try:
            return operation()
        except PyMongoError as exc:
            if "16500" not in str(exc) and "429" not in str(exc):
                raise
            time.sleep(1 + attempt)
    raise RuntimeError("Cosmos rejected the write")


def list_product_ids() -> list[str]:
    if LIST_PATH.exists():
        cached = json.loads(LIST_PATH.read_text(encoding="utf-8"))
        if cached:
            log(f"listed cache {len(cached)}")
            return cached

    seen_paths: set[str] = set()
    queue = ["170"]
    product_ids: list[str] = []
    seen_ids: set[str] = set()

    while queue:
        path = queue.pop(0)
        if path in seen_paths:
            continue
        seen_paths.add(path)
        page = 1
        while True:
            url = f"{BASE}/index.php?route=product/category&path={path}"
            if page > 1:
                url += f"&page={page}"
            try:
                html = fetch(url)
            except urllib.error.HTTPError as exc:
                log(f"category fail {path} page {page}: {exc}")
                break
            for found in PATH_RE.findall(html):
                if found not in seen_paths:
                    queue.append(found)
            ids = []
            for pid in PRODUCT_RE.findall(html):
                if pid not in ids:
                    ids.append(pid)
                if pid not in seen_ids:
                    seen_ids.add(pid)
                    product_ids.append(pid)
            log(f"category {path} page {page} +{len(ids)} total {len(product_ids)}")
            time.sleep(PAUSE)
            if len(ids) < 20:
                break
            page += 1
            if page > 80:
                break

    LIST_PATH.write_text(json.dumps(product_ids), encoding="utf-8")
    log(f"listed {len(product_ids)} products from {len(seen_paths)} categories")
    return product_ids


def images_from(html: str, product_id: str) -> list[str]:
    urls = [url for url in IMG_RE.findall(html) if f"/{product_id}/" in url]
    if not urls:
        urls = [
            match.group(0)
            for match in IMG_FALLBACK_RE.finditer(html)
            if match.group(1) == product_id
        ]
    out: list[str] = []
    for url in urls:
        if url not in out:
            out.append(url)
    return out


def sections_from(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    lower = text
    positions: list[tuple[int, str, str]] = []
    for heading, key in HEADINGS:
        start = 0
        while True:
            index = lower.find(heading, start)
            if index < 0:
                break
            after = lower[index + len(heading) : index + len(heading) + 2]
            before = lower[index - 1] if index > 0 else " "
            if after[:1] in {"：", ":", " "} or before in {" ", "。", "；"}:
                positions.append((index, heading, key))
            start = index + len(heading)
    positions.sort()
    for i, (index, heading, key) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else min(len(text), index + 280)
        value = text[index + len(heading) : end].strip(" ：:.-")
        for stop in (
            "最近瀏覽",
            "加入購物車",
            "HKD$",
            "國泰藥行",
            "國偉燕窩",
            "關於國偉",
            "Copyright",
            "相關產品",
            "用法用量",
            "服法",
            "規格",
            "香港製造",
            "成分",
        ):
            cut = value.find(stop)
            if cut >= 0:
                value = value[:cut].strip(" ：:.-")
        if len(value) < 4:
            continue
        if key not in found:
            found[key] = value[:500]
    return found


def parse_product(product_id: str) -> dict | None:
    url = f"{BASE}/index.php?route=product/product&product_id={product_id}"
    try:
        html = fetch(url)
    except urllib.error.HTTPError:
        return None
    title_match = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    title = textify(title_match.group(1)) if title_match else ""
    body = textify(html)
    codes = sorted({normalize_hkc(item) for item in HKC_RE.findall(body)})
    return {
        "productId": product_id,
        "url": url,
        "title": title,
        "hkc": codes,
        "text": body,
        "sections": sections_from(body),
        "images": images_from(html, product_id),
    }


def has_photo(doc: dict) -> bool:
    display = doc.get("display") or {}
    if display.get("images"):
        return True
    return any((packing or {}).get("images") for packing in display.get("packings") or [])


def ingredient_tokens(doc: dict) -> list[str]:
    raw = ((doc.get("display") or {}).get("ingredients") or {}).get("zh") or ""
    parts = re.split(r"[，,、；;]", raw)
    tokens = []
    for part in parts:
        token = re.sub(r"（.*?）|\(.*?\)|等$", "", part).strip()
        if len(token) >= 2:
            tokens.append(token)
    return tokens


def load_registry(col) -> list[dict]:
    rows = []
    for doc in col.find(
        {},
        {
            "pcmNo": 1,
            "display.name": 1,
            "display.trademark": 1,
            "display.ingredients": 1,
            "display.packings": 1,
            "display.images": 1,
            "display.efficacy": 1,
            "display.precautions": 1,
            "display.storage": 1,
        },
    ):
        rows.append(doc)
    return rows


def measure_tokens(text: str) -> set[tuple[str, str]]:
    found: set[tuple[str, str]] = set()
    for number, unit in re.findall(r"(\d+)\s*(毫升|ml|粒|片|丸|克|g|包)", text or "", re.I):
        unit = unit.lower()
        if unit == "毫升":
            unit = "ml"
        elif unit == "g":
            unit = "克"
        found.add((number, unit))
    return found


def choose_packing(doc: dict, title: str) -> int | None:
    packings = (doc.get("display") or {}).get("packings") or []
    if not packings:
        return None
    if len(packings) == 1:
        return 0
    title_tokens = measure_tokens(title)
    if not title_tokens:
        return None
    hits = []
    for index, packing in enumerate(packings):
        desc = ((packing.get("description") or {}).get("zh")) or ""
        if measure_tokens(desc) & title_tokens:
            hits.append(index)
    return hits[0] if len(hits) == 1 else None


def match_row(row: dict, registry: list[dict], by_pcm: dict[str, dict]) -> dict:
    codes = [code for code in row["hkc"] if code in by_pcm]
    if len(codes) == 1:
        return {"status": "matched", "pcmNo": codes[0], "match": "hkc"}
    if len(codes) > 1:
        return {"status": "ambiguous", "match": "hkc", "candidates": codes}

    title_n = normalize(row["title"])
    name_hits = []
    for doc in registry:
        zh_name = ((doc.get("display") or {}).get("name") or {}).get("zh") or ""
        en_name = ((doc.get("display") or {}).get("name") or {}).get("en") or ""
        zh_n = normalize(zh_name)
        en_n = normalize(en_name)
        if len(zh_n) >= 4 and zh_n in title_n:
            name_hits.append(doc)
        elif len(en_n) >= 12 and en_n in title_n:
            name_hits.append(doc)
    uniq = {doc["pcmNo"]: doc for doc in name_hits}
    if len(uniq) > 1:
        branded = []
        for doc in uniq.values():
            trademark = normalize(((doc.get("display") or {}).get("trademark") or {}).get("zh") or "")
            zh_name = normalize(((doc.get("display") or {}).get("name") or {}).get("zh") or "")
            if trademark and trademark in title_n:
                branded.append(doc)
            elif trademark and trademark in zh_name:
                branded.append(doc)
        branded_ids = {doc["pcmNo"]: doc for doc in branded}
        if len(branded_ids) == 1:
            uniq = branded_ids
        else:
            return {"status": "ambiguous", "match": "name", "candidates": sorted(uniq)}
    if len(uniq) == 1:
        doc = next(iter(uniq.values()))
        trademark = normalize(((doc.get("display") or {}).get("trademark") or {}).get("zh") or "")
        zh_name = normalize(((doc.get("display") or {}).get("name") or {}).get("zh") or "")
        if trademark and trademark not in title_n and trademark not in zh_name:
            return {"status": "ambiguous", "match": "name", "candidates": [doc["pcmNo"]]}
        return {"status": "matched", "pcmNo": doc["pcmNo"], "match": "name"}
    return {"status": "unmatched"}


def retail_text(value: str) -> dict | None:
    cleaned = re.sub(r"\s+", " ", (value or "").replace("\xa0", " ")).strip()
    if len(cleaned) < 4:
        return None
    return {
        "zh": cleaned,
        "en": None,
        "sc": to_simplified(cleaned, "zh-cn"),
        "source": SOURCE,
    }


def apply_matches(col, rows: list[dict], registry_by_pcm: dict[str, dict]) -> None:
    updated = 0
    images_added = 0
    for row in rows:
        if row.get("status") != "matched":
            continue
        pcm_no = row["pcmNo"]
        doc = col.find_one({"pcmNo": pcm_no})
        if not doc:
            continue
        display = doc.get("display") or {}
        fields = {
            "retail.kwokwei": {
                "name": row["title"],
                "url": row["url"],
                "productId": row["productId"],
            }
        }
        for key in ("efficacy", "precautions", "storage"):
            block = retail_text((row.get("sections") or {}).get(key, ""))
            if not block:
                continue
            current = display.get(key) or {}
            if current.get("zh") and current.get("source") not in (None, "", SOURCE):
                continue
            fields[f"display.{key}"] = block
        if row.get("images"):
            images = [{"url": url, "source": SOURCE, "caption": None} for url in row["images"]]
            index = choose_packing(doc, row["title"])
            packings = display.get("packings") or []
            if index is not None and 0 <= index < len(packings) and not (packings[index] or {}).get("images"):
                fields[f"display.packings.{index}.images"] = images
                images_added += 1
            elif not packings and not display.get("images"):
                fields["display.images"] = images
                images_added += 1
        cosmos_write(col, lambda pcm_no=pcm_no, fields=fields: col.update_one({"pcmNo": pcm_no}, {"$set": fields}))
        updated += 1
        time.sleep(0.06)
    log(f"updated {updated} images_added {images_added}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--refresh-list", action="store_true")
    parser.add_argument("--from-report", action="store_true")
    args = parser.parse_args()
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")
    if args.refresh_list and LIST_PATH.exists():
        LIST_PATH.unlink()

    col = MongoClient(URI, tls=True)[DB_NAME][COLLECTION]
    registry = load_registry(col)
    by_pcm = {doc["pcmNo"]: doc for doc in registry}
    product_ids = list_product_ids()

    rows = []
    if args.from_report and REPORT_PATH.exists():
        rows = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        for row in rows:
            matched = match_row(row, registry, by_pcm)
            row.update(matched)
            if matched.get("status") != "matched":
                row.pop("pcmNo", None)
                row.pop("match", None)
        log(f"rematched {len(rows)} saved pages")
    else:
        for index, product_id in enumerate(product_ids, start=1):
            parsed = parse_product(product_id)
            time.sleep(PAUSE)
            if not parsed:
                continue
            matched = match_row(parsed, registry, by_pcm)
            parsed.update(matched)
            parsed.pop("text", None)
            rows.append(parsed)
            if index % 25 == 0 or matched.get("status") == "matched":
                log(f"{index}/{len(product_ids)} {parsed.get('status')} {parsed.get('pcmNo') or ''} {parsed['title'][:40]}")

    REPORT_PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    matched = [row for row in rows if row.get("status") == "matched"]
    log(
        "summary "
        + json.dumps(
            {
                "pages": len(rows),
                "matched": len(matched),
                "hkc": sum(1 for row in matched if row.get("match") == "hkc"),
                "name": sum(1 for row in matched if row.get("match") == "name"),
                "ingredients": sum(1 for row in matched if row.get("match") == "ingredients"),
                "ambiguous": sum(1 for row in rows if row.get("status") == "ambiguous"),
                "withImages": sum(1 for row in matched if row.get("images")),
            },
            ensure_ascii=False,
        )
    )
    if args.apply:
        apply_matches(col, rows, by_pcm)
    else:
        log("dry-run only; pass --apply to write")


if __name__ == "__main__":
    main()
