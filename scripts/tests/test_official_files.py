from datetime import date
from pathlib import Path

from official_files import purge_old_downloads, save_download


def test_purge_deletes_only_files_older_than_30_days(tmp_path: Path):
    old_dir = tmp_path / "2026-11-01"
    keep_dir = tmp_path / "2026-12-10"
    old_dir.mkdir()
    keep_dir.mkdir()
    old_xml = save_download(old_dir, "list_of_pcm_en.xml", b"<xml />")
    keep_csv = save_download(keep_dir, "search-results-download_en.csv", b"a,b")

    deleted = purge_old_downloads(tmp_path, today=date(2026, 12, 28), keep_days=30)

    assert old_xml in deleted
    assert not old_xml.exists()
    assert keep_csv.exists()
    assert not old_dir.exists()
