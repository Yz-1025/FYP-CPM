from __future__ import annotations

import urllib.request
from datetime import date, datetime
from pathlib import Path

EN_URL = "https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_en.xml"
TC_URL = "https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_tc.xml"


def save_download(directory: Path, filename: str, data: bytes) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    path.write_bytes(data)
    return path


def download_official_xml(target_dir: Path, opener=urllib.request.urlopen) -> tuple[Path, Path]:
    en_bytes = opener(EN_URL, timeout=60).read()
    tc_bytes = opener(TC_URL, timeout=60).read()
    if not en_bytes or not tc_bytes:
        raise ValueError("Official XML download returned empty content")
    en_path = save_download(target_dir, "list_of_pcm_en.xml", en_bytes)
    tc_path = save_download(target_dir, "list_of_pcm_tc.xml", tc_bytes)
    return en_path, tc_path


def purge_old_downloads(root: Path, today: date, keep_days: int = 30) -> list[Path]:
    deleted: list[Path] = []
    if not root.exists():
        return deleted

    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        try:
            folder_date = datetime.strptime(child.name, "%Y-%m-%d").date()
        except ValueError:
            continue
        age = (today - folder_date).days
        if age <= keep_days:
            continue
        for path in child.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".xml", ".csv"}:
                path.unlink()
                deleted.append(path)
        if child.exists() and not any(child.iterdir()):
            child.rmdir()
    return deleted
