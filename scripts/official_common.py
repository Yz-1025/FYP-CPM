from __future__ import annotations

import re
from datetime import datetime, timezone

from zhconv import convert as zhconv_convert


def to_simplified(text: str | None) -> str | None:
    if not text:
        return None
    return zhconv_convert(text, "zh-cn")


def localized(
    en: str | None,
    zh: str | None,
    sc: str | None = None,
    source: str | None = "official",
) -> dict:
    return {"zh": zh or None, "en": en or None, "sc": sc or None, "source": source}


def empty_supplementary_field() -> dict:
    return {"zh": None, "en": None, "sc": None, "source": None}


def normalize_ingredients(text: str | None) -> str | None:
    if not text:
        return None
    t = text.strip()
    if t.upper() == "ONLY DISPLAYED IN CHINESE VERSION":
        return None
    return t


def parse_pack_lines(text: str | None) -> list[str]:
    if not text or not text.strip():
        return []
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    out: list[str] = []
    for line in lines:
        match = re.match(r"^\d+\.\s*(.*)$", line)
        out.append((match.group(1) if match else line).strip())
    return out


def merge_packings(en_text: str, tc_text: str, sc_text: str) -> list[dict]:
    en_lines = parse_pack_lines(en_text)
    tc_lines = parse_pack_lines(tc_text)
    sc_lines = parse_pack_lines(sc_text)
    count = max(len(en_lines), len(tc_lines), len(sc_lines), 1 if (en_text or tc_text or sc_text) else 0)
    packings: list[dict] = []
    for i in range(count):
        packings.append(
            {
                "id": f"{i + 1:02d}",
                "description": localized(
                    en_lines[i] if i < len(en_lines) else None,
                    tc_lines[i] if i < len(tc_lines) else None,
                    sc_lines[i] if i < len(sc_lines) else None,
                    "official",
                ),
            }
        )
    return packings


def official_meta() -> dict:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "official.source": "Chinese Medicine Council of Hong Kong — PCM registry export",
        "official.importedAt": now,
        "official.format": "csv",
    }


def on_insert_fields() -> dict:
    return {
        "display.efficacy": empty_supplementary_field(),
        "display.contraindications": empty_supplementary_field(),
        "display.precautions": empty_supplementary_field(),
        "display.images": [],
    }
