"""
Crawl Nong's (農本方) product pages on purapharm.com and attach brand text.

The products index is only an introduction. Product pages are collected from
the whole Traditional Chinese catalog: the holistic and therapeutic sections,
their subpages, and the product sitemap. A category filter is not used as the
source of the list.

A page is kept when it prints an HKC number that exists in the database, or
when the title or ingredients match a product whose trademark is 農本方,
NONG'S, 培力, or PURAPHARM. Official registry fields are not changed.
Efficacy, disclaimer, and storage are stored with source "nongs".

Usage:
  python import_purapharm.py
  python import_purapharm.py --apply
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import html as html_lib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit, urlunsplit

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from zhconv import convert as to_simplified

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DB_NAME = os.environ.get("MONGODB_DB_NAME", "hk_cpm")
COLLECTION = os.environ.get("MONGODB_COLLECTION", "cpm_products")
URI = os.environ.get("COSMOS_CONNECTION_STRING") or os.environ.get("MONGODB_URI")

ORIGIN = "https://www.purapharm.com"
SEEDS = [
    ORIGIN + "/zh-hant/products/holistic/",
    ORIGIN + "/zh-hant/products/therapeutic/",
    ORIGIN + "/sitemap.xml",
]
SITEMAP = ORIGIN + "/product-sitemap.xml"
HEADERS = {"User-Agent": "HK-CPM-FYP/0.1 (student project)"}
PAUSE = 0.35
REPORT_PATH = Path(__file__).resolve().parent / "_purapharm_report.json"
CACHE_DIR = Path(__file__).resolve().parent / "_pura_cache"
SOURCE = "nongs"

HKC_RE = re.compile(r"HKC-\d{5}", re.IGNORECASE)
HREF_RE = re.compile(r'href="([^"]+)"', re.IGNORECASE)
IMG_RE = re.compile(
    r'<img[^>]+src="(https://www\.purapharm\.com/wp-content/uploads/[^"]+)"',
    re.IGNORECASE,
)
TAG_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"[\s\u3000,，.。/／\\|:：;；\-—_()（）\[\]【】'\"“”®™©]+")
VARIANT_MAP = str.maketrans(
    {"陀": "佗", "託": "托", "羣": "群", "峯": "峰", "裏": "裡", "祕": "秘", "衞": "衛", "著": "着", "薑": "姜"}
)
BRAND_NEEDLES = ("農本方", "nongs", "培力", "purapharm")
INGREDIENT_SPLIT = re.compile(r"[、，,；;及與与和/]")
UNIT_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(毫升|ml|mL|ML|克|g|粒|片|包|瓶|盒)",
    re.IGNORECASE,
)
FORMS = ("膠囊", "沖劑", "顆粒", "丸", "藥油", "軟膏", "膏", "茶", "飲")

EFFICACY_HEADS = {"功能", "功效", "藥效", "药效", "主治"}
FEATURE_HEADS = {"產品特色", "产品特色"}
INTRO_HEADS = {"產品介紹", "产品介绍"}
INGREDIENT_HEADS = {"成份", "成分", "有效成份", "有效成分"}
STORAGE_HEADS = {"儲存", "儲存方式", "儲藏", "保存", "保存方法"}
DISCLAIMER_HEADS = {"免責聲明", "免責", "免责声明", "注意事項", "注意事项", "警告"}
CAUTION_HEADS = {"注意", "禁忌", "禁忌症", "慎用"}
SKIP_HEADS = {
    "配方出典",
    "包裝及服法",
    "包裝",
    "规格",
    "規格",
    "詳細資料",
    "详细资料",
    "淨重",
    "净重",
    "總重量",
    "总重量",
    "用法用量",
    "用法",
    "劑型",
    "剂型",
    "其他產品",
    "相關產品",
}


def fetch(url: str) -> str:
    CACHE_DIR.mkdir(exist_ok=True)
    cache_path = CACHE_DIR / (hashlib.md5(url.encode("utf-8")).hexdigest() + ".html")
    if cache_path.exists():
        return cache_path.read_text(encoding="utf-8")
    parts = urlsplit(url)
    safe = urlunsplit((parts.scheme, parts.netloc, quote(parts.path, safe="/%"), parts.query, ""))
    request = urllib.request.Request(safe, headers=HEADERS)
    last_error: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                body = response.read().decode("utf-8", "replace")
                cache_path.write_text(body, encoding="utf-8")
                return body
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code not in (429, 500, 502, 503):
                raise
            time.sleep(1 + attempt)
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            time.sleep(1 + attempt)
    raise RuntimeError(f"fetch failed {url}: {last_error}")


def canon(url: str, base: str = ORIGIN) -> str:
    full = urljoin(base, html_lib.unescape(url)).split("#")[0].split("?")[0]
    if full.endswith("/feed") or full.endswith("/feed/"):
        return ""
    if not full.startswith(ORIGIN):
        return ""
    if full.endswith("/") is False and "/product" in full:
        full += "/"
    return full


def collect_product_urls() -> list[str]:
    products: list[str] = []
    known: set[str] = set()
    listing: list[str] = []
    seen_listing: set[str] = set()

    def add_product(url: str) -> None:
        if "/zh-hant/product/" not in url:
            return
        if url in known:
            return
        known.add(url)
        products.append(url)

    def add_listing(url: str) -> None:
        if url in seen_listing:
            return
        if "/zh-hant/products/holistic" in url or "/zh-hant/products/therapeutic" in url:
            seen_listing.add(url)
            listing.append(url)

    for seed in (ORIGIN + "/zh-hant/products/holistic/", ORIGIN + "/zh-hant/products/therapeutic/"):
        add_listing(seed)

    sitemap = fetch(SITEMAP)
    for loc in re.findall(r"<loc>(.*?)</loc>", sitemap):
        url = canon(html_lib.unescape(loc))
        add_product(url)
    print(f"sitemap products {len(products)}", flush=True)

    while listing:
        page = listing.pop(0)
        try:
            body = fetch(page)
        except Exception as exc:
            print(f"list fail {page} {exc}", flush=True)
            continue
        found = 0
        for href in HREF_RE.findall(body):
            url = canon(href, page)
            if not url:
                continue
            before = len(products)
            add_product(url)
            if len(products) != before:
                found += 1
            add_listing(url)
        print(f"listing {page} new products {found}", flush=True)
        time.sleep(PAUSE)
    return products


def plain(value: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", value or "", flags=re.IGNORECASE)
    text = re.sub(r"</(?:p|div|li|h[1-6]|tr|td)>", "\n", text, flags=re.IGNORECASE)
    text = TAG_RE.sub("", text)
    text = html_lib.unescape(text).replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s+", "\n", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def fold(value: str | None) -> str:
    return SPACE_RE.sub("", value or "").casefold().translate(VARIANT_MAP)


def lines_of(chunk: str) -> list[str]:
    text = re.sub(r"<script[\s\S]*?</script>", " ", chunk, flags=re.IGNORECASE)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<!--[\s\S]*?-->", " ", text)
    text = re.sub(r'<ul class="nav nav-tabs"[\s\S]*?</ul>', " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</(?:p|div|li|h[1-6]|tr)>", "\n", text, flags=re.IGNORECASE)
    text = TAG_RE.sub("", text)
    text = html_lib.unescape(text).replace("\xa0", " ")
    lines = []
    for line in text.splitlines():
        cleaned = re.sub(r"\s+", " ", line).strip(" \t：:")
        if cleaned and cleaned not in {"«", "»"}:
            lines.append(cleaned)
    return lines


def heading_key(line: str) -> str | None:
    token = re.sub(r"[：:\s]", "", line)
    groups = (
        ("efficacy", EFFICACY_HEADS),
        ("feature", FEATURE_HEADS),
        ("intro", INTRO_HEADS),
        ("ingredients", INGREDIENT_HEADS),
        ("storage", STORAGE_HEADS),
        ("disclaimer", DISCLAIMER_HEADS),
        ("caution", CAUTION_HEADS),
        ("skip", SKIP_HEADS),
    )
    for key, names in groups:
        if token in names:
            return key
    return None


def useful_line(line: str) -> bool:
    if not line or line.startswith(("«", "^", "*", "#")):
        return False
    if "返回" in line or "上一產品" in line or "下一產品" in line:
        return False
    if "銷量第一" in line or "歐睿國際" in line:
        return False
    if "註冊編號" in line or re.fullmatch(r"HKC-\d{5}", line, re.IGNORECASE):
        return False
    if "var " in line or "function(" in line or "<div" in line or "<span" in line:
        return False
    if line in {"- 請選擇 -", "立即購買", "產品介紹", "詳細資料", "規格", "首頁"}:
        return False
    if "每人體質不同" in line or "諮詢註冊中醫師" in line or "咨询注册中医师" in line:
        return False
    return True


def parse_sections(lines: list[str], title: str = "") -> dict[str, str]:
    buckets: dict[str, list[str]] = {
        "intro": [],
        "feature": [],
        "efficacy": [],
        "ingredients": [],
        "storage": [],
        "disclaimer": [],
        "caution": [],
    }
    current = "intro"
    for line in lines:
        if re.match(r"^(用法用量|用法|包裝|劑型|淨重|總重量|規格)\s*[：:]", line):
            current = None
            continue
        inline = re.match(
            r"^(功能|功效|藥效|成份|成分|有效成份|有效成分|儲存|儲存方式|儲藏|保存|免責聲明|注意事項|注意|禁忌|禁忌症)\s*[：:]\s*(.+)$",
            line,
        )
        if inline:
            key = heading_key(inline.group(1)) or "skip"
            current = key if key != "skip" else None
            if key in buckets and useful_line(inline.group(2)):
                buckets[key].append(inline.group(2).strip())
            continue
        key = heading_key(line)
        if key:
            current = None if key == "skip" else key
            continue
        if current in buckets and useful_line(line):
            buckets[current].append(line)

    title_fold = fold(title)
    intro = [
        line
        for line in buckets["intro"]
        if "container" not in line and fold(line) != title_fold and not line.endswith('">')
    ]
    if buckets["efficacy"]:
        efficacy = "\n".join(buckets["efficacy"]).strip()
    elif intro:
        efficacy = intro[0].strip()
    else:
        features = [line for line in buckets["feature"] if "即沖即服" not in line and "獨立包裝" not in line]
        efficacy = "\n".join(features).strip()
    disclaimer_lines = list(buckets["disclaimer"])
    for line in lines:
        if "每人體質不同" in line or "諮詢註冊中醫師" in line:
            cleaned = plain(line)
            if cleaned and cleaned not in disclaimer_lines:
                disclaimer_lines.append(cleaned)
    return {
        "efficacy": efficacy,
        "ingredients": "\n".join(buckets["ingredients"]).strip(),
        "storage": "\n".join(buckets["storage"]).strip(),
        "disclaimer": "\n".join(disclaimer_lines).strip(),
        "contraindications": "\n".join(buckets["caution"]).strip(),
    }


def images_from(html: str) -> list[str]:
    main_at = html.find("<main")
    if main_at < 0:
        main_at = 0
    side = html.find("product-content-right", main_at)
    end = side if side > main_at else html.find("<footer", main_at)
    region = html[main_at:end if end > main_at else main_at + 20000]
    urls = []
    for match in IMG_RE.finditer(region):
        url = html_lib.unescape(match.group(1)).split("?")[0]
        if re.search(r"-\d+x\d+\.", url):
            continue
        lowered = url.lower()
        if any(token in lowered for token in ("logo", "apple", "google_play", "icon", "banner", "diagram", "research", "conclusion")):
            continue
        if url not in urls:
            urls.append(url)
    return urls


def left_column(html: str) -> str:
    marker = html.find("product-content-container")
    if marker > 0:
        start = html.rfind("<", 0, marker)
    else:
        start = html.find("<h1")
    if start < 0:
        start = 0
    side = html.find("product-content-right", start)
    if side > start:
        end = html.rfind("<", start, side)
        if end < start:
            end = side
    else:
        end = html.find("<footer", start)
    return html[start:end if end > start else None]


def title_from(column: str) -> str:
    match = re.search(r"<h1[^>]*>(.*?)</h1>", column, re.DOTALL | re.IGNORECASE)
    return plain(match.group(1)) if match else ""


def parse_product(url: str) -> dict:
    body = fetch(url)
    column = left_column(body)
    title = title_from(column)
    sections = parse_sections(lines_of(column), title)
    numbers = sorted({item.upper() for item in HKC_RE.findall(column)})
    if fold(sections.get("efficacy")) == fold(title):
        sections["efficacy"] = ""
    return {
        "url": url,
        "title": title,
        "hkc": numbers,
        "sections": sections,
        "images": images_from(body),
    }


def brand_record(record: dict) -> bool:
    blob = fold((record.get("tm_zh") or "") + (record.get("tm_en") or ""))
    return any(fold(needle) in blob for needle in BRAND_NEEDLES)


def tokens(text: str | None) -> set[str]:
    found = set()
    for part in INGREDIENT_SPLIT.split(text or ""):
        token = fold(part)
        if len(token) >= 2:
            found.add(token)
    return found


def cjk(char: str) -> bool:
    return "\u4e00" <= char <= "\u9fff"


def name_score(title: str, official: str) -> int:
    name = (official or "").replace("®", "").replace("™", "").strip()
    if len(fold(name)) < 2:
        return 0
    text = (title or "").replace("®", "").replace("™", "")
    for noise in ("農本方", "培力", "天然頂級", "嵐國", "安固生", "益抗適", "烏髮濃", "金靈芝"):
        if not name.startswith(noise):
            text = text.replace(noise, " ")
    index = text.find(name)
    if index < 0:
        return 0
    before = text[index - 1] if index else " "
    rest = text[index + len(name) :]
    after = rest[:1] or " "
    if cjk(before):
        return 0
    if cjk(after) and not rest.lstrip().startswith(FORMS):
        return 0
    return len(fold(name))


def retail_kind_clash(title: str, record: dict) -> bool:
    """Keep a raw-herb or drink page off a granule registration with the same herb name."""
    form = record.get("dosage") or ""
    blob = (record.get("name_zh") or "") + form + (record.get("packings") or "")
    if "純萃飲" in title or "洗髮" in title:
        return "飲" not in blob and "洗" not in blob
    if any(token in title for token in ("天然頂級", "片裝", "條裝")):
        return "顆粒" in form or "沖劑" in form
    if "沖劑" in title and "沖劑" not in (record.get("name_zh") or "") and "包" not in (record.get("packings") or ""):
        return True
    if "膠囊" in title and "膠囊" not in blob and "粒" not in (record.get("packings") or ""):
        return True
    return False


def ingredient_score(page_text: str, official: str) -> int:
    left = tokens(page_text)
    right = tokens(official)
    if len(left) < 3 or len(right) < 3:
        return 0
    shared = left & right
    if len(shared) < 3:
        return 0
    if len(shared) / min(len(left), len(right)) < 0.6:
        return 0
    return len(shared)


def quantities(text: str) -> set[tuple[str, str]]:
    found = set()
    for match in UNIT_RE.finditer(text or ""):
        number = match.group(1)
        if "." in number:
            number = number.rstrip("0").rstrip(".")
        found.add((number, match.group(2).lower()))
    return found


def form_score(title: str, record: dict) -> int:
    blob = (record.get("name_zh") or "") + " " + (record.get("packings") or "")
    return sum(1 for form in FORMS if form in title and form in blob)


def quantity_score(title: str, record: dict) -> int:
    wanted = quantities(title)
    if not wanted:
        return 0
    have = quantities(record.get("packings") or "")
    if wanted <= have:
        return len(wanted)
    return 0


def load_official(col) -> list[dict]:
    records = []
    cursor = col.find(
        {},
        {
            "pcmNo": 1,
            "display.name.zh": 1,
            "display.name.en": 1,
            "display.trademark.zh": 1,
            "display.trademark.en": 1,
            "display.ingredients.zh": 1,
            "display.dosageForm.zh": 1,
            "display.packings.description.zh": 1,
        },
    )
    for doc in cursor:
        pcm_no = doc.get("pcmNo")
        if not pcm_no:
            continue
        display = doc.get("display") or {}
        name = display.get("name") or {}
        trademark = display.get("trademark") or {}
        ingredients = display.get("ingredients") or {}
        dosage = display.get("dosageForm") or {}
        packings = display.get("packings") or []
        packing_text = " ".join(
            ((packing.get("description") or {}).get("zh") or "") for packing in packings
        )
        records.append(
            {
                "pcmNo": pcm_no,
                "name_zh": name.get("zh") or "",
                "name_en": name.get("en") or "",
                "tm_zh": trademark.get("zh") or "",
                "tm_en": trademark.get("en") or "",
                "ingredients": ingredients.get("zh") or "",
                "dosage": dosage.get("zh") or "",
                "packings": packing_text,
            }
        )
    return records


def match_page(page: dict, records: list[dict], by_hkc: dict[str, dict]) -> tuple[list[dict], str]:
    hkc_hits = [by_hkc[number] for number in page["hkc"] if number in by_hkc]
    if page["hkc"] and hkc_hits:
        return hkc_hits, "hkc"
    if page["hkc"] and not hkc_hits:
        pass

    ranked = []
    ingredient_text = page["title"] + "\n" + page["sections"].get("ingredients", "")
    for record in records:
        if not brand_record(record) or retail_kind_clash(page["title"], record):
            continue
        score = max(name_score(page["title"], record["name_zh"]), name_score(page["title"], record["name_en"]))
        ingredients = ingredient_score(ingredient_text, record["ingredients"])
        if score < 2 and ingredients < 3:
            continue
        ranked.append(
            (
                score,
                form_score(page["title"], record),
                quantity_score(page["title"], record),
                ingredients,
                record,
            )
        )
    if not ranked:
        return [], ""
    ranked.sort(key=lambda item: item[:4], reverse=True)
    best = ranked[0][:4]
    chosen = [item[4] for item in ranked if item[:4] == best]
    if best[0] < 2 and len(chosen) != 1:
        return [], ""
    if len(chosen) > 4:
        return [], ""
    return chosen, "name" if best[0] >= 2 else "ingredients"


def retail_text(value: str) -> dict | None:
    cleaned = plain(value)
    if not cleaned:
        return None
    return {
        "zh": cleaned,
        "en": None,
        "sc": to_simplified(cleaned, "zh-cn"),
        "source": SOURCE,
    }


def cosmos_write(operation):
    for attempt in range(6):
        try:
            return operation()
        except PyMongoError as exc:
            if "16500" not in str(exc) and "429" not in str(exc):
                raise
            time.sleep(1 + attempt)
    raise RuntimeError("Cosmos rejected the write")


def clear_previous(col) -> None:
    cursor = col.find(
        {"retail.nongs": {"$exists": True}},
        {
            "pcmNo": 1,
            "display.efficacy.source": 1,
            "display.precautions.source": 1,
            "display.contraindications.source": 1,
            "display.storage.source": 1,
            "display.images.source": 1,
        },
    )
    cleared = 0
    for doc in cursor:
        display = doc.get("display") or {}
        unset = {"retail.nongs": ""}
        for key in ("efficacy", "precautions", "contraindications", "storage"):
            if (display.get(key) or {}).get("source") == SOURCE:
                unset[f"display.{key}"] = ""
        images = display.get("images") or []
        if images and all((image or {}).get("source") == SOURCE for image in images):
            unset["display.images"] = ""
        cosmos_write(lambda pcm_no=doc["pcmNo"], unset=unset: col.update_one({"pcmNo": pcm_no}, {"$unset": unset}))
        cleared += 1
        time.sleep(0.1)
    print(f"cleared previous nongs rows {cleared}", flush=True)


def apply_rows(col, rows: list[dict]) -> None:
    clear_previous(col)
    updated = 0
    for row in rows:
        if row.get("status") != "matched":
            continue
        fields = {
            "retail.nongs": {
                "name": row["title"],
                "url": row["url"],
                "match": row["match"],
            }
        }
        efficacy = retail_text(row["sections"].get("efficacy", ""))
        disclaimer = retail_text(row["sections"].get("disclaimer", ""))
        caution = retail_text(row["sections"].get("contraindications", ""))
        storage = retail_text(row["sections"].get("storage", ""))
        if efficacy:
            fields["display.efficacy"] = efficacy
        if disclaimer:
            fields["display.precautions"] = disclaimer
        if caution:
            fields["display.contraindications"] = caution
        if storage:
            fields["display.storage"] = storage
        if row["images"]:
            fields["display.images"] = [
                {"url": url, "source": SOURCE, "caption": None} for url in row["images"]
            ]
        pcm_no = row["pcmNo"]
        result = cosmos_write(
            lambda pcm_no=pcm_no, fields=fields: col.update_one({"pcmNo": pcm_no}, {"$set": fields})
        )
        if result.matched_count:
            updated += 1
        time.sleep(0.15)
    print(f"updated {updated}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--max-products", type=int, default=0)
    args = parser.parse_args()
    if not URI:
        raise SystemExit("Set COSMOS_CONNECTION_STRING in .env")

    urls = collect_product_urls()
    if args.max_products:
        urls = urls[: args.max_products]

    pages = []
    for index, url in enumerate(urls, start=1):
        try:
            page = parse_product(url)
        except Exception as exc:
            print(f"fail {url} {exc}", flush=True)
            continue
        pages.append(page)
        print(f"{index}/{len(urls)} {page['title'] or url}", flush=True)
        time.sleep(PAUSE)

    counts = Counter(url for page in pages for url in page["images"])
    for page in pages:
        page["images"] = [url for url in page["images"] if counts[url] < 4]

    client = MongoClient(URI, tls=True)
    col = client[DB_NAME][COLLECTION]
    records = load_official(col)
    by_hkc = {record["pcmNo"]: record for record in records}
    print(f"official records {len(records)}", flush=True)

    rows = []
    for page in pages:
        chosen, how = match_page(page, records, by_hkc)
        useful = any(page["sections"].get(key) for key in ("efficacy", "storage", "disclaimer", "contraindications")) or page["images"]
        if not chosen or not useful:
            rows.append({**page, "status": "unmatched", "match": ""})
            continue
        for record in chosen:
            rows.append(
                {
                    "pcmNo": record["pcmNo"],
                    "official": record["name_zh"],
                    "trademark": record["tm_zh"] or record["tm_en"],
                    "title": page["title"],
                    "url": page["url"],
                    "sections": page["sections"],
                    "images": page["images"],
                    "hkc": page["hkc"],
                    "match": how,
                    "status": "matched",
                }
            )

    REPORT_PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    matched = [row for row in rows if row["status"] == "matched"]
    unmatched = [row for row in rows if row["status"] == "unmatched" and row.get("title")]
    print(f"matched {len(matched)} unmatched pages {len(unmatched)}", flush=True)
    for row in matched:
        efficacy = (row["sections"].get("efficacy") or "").replace("\n", " ")[:40]
        print(
            f"  {row['match']} {row['pcmNo']} {row['official']} <= {row['title']} img {len(row['images'])} {efficacy}",
            flush=True,
        )
    if args.apply:
        apply_rows(col, rows)
    client.close()


if __name__ == "__main__":
    main()
