# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
data = json.loads((ROOT / "data" / "brand_results" / "master_classification.json").read_text(encoding="utf-8"))
brands = data["brands"]
holders = data["holders"]
no_tm = data["no_trademark"]

STATUS = ["可用", "不可用", "需要人工審查"]


def brand_line(r):
    holders = "；".join(f"{h[0]}({h[1]})" for h in (r.get("holders") or [])[:3])
    url = r.get("url") or "—"
    note = (r.get("notes") or r.get("evidence") or "").replace("\n", " ")
    if len(note) > 80:
        note = note[:77] + "..."
    return f"| {r['brand']} | {r['count']} | {holders} | {url} | {note} |"


def holder_line(r):
    url = r.get("url") or "—"
    note = (r.get("evidence") or "").replace("\n", " ")
    if len(note) > 80:
        note = note[:77] + "..."
    return f"| {r['holder']} | {r['count']} | {url} | {note} |"


lines = []
lines.append("# Phase 3 來源甄別總名單：資料庫品牌與持有人")
lines.append("")
lines.append("日期：2026-12-29")
lines.append("")
lines.append("對照庫：Azure Cosmos DB `cpm_products`，只讀，共 8,407 條。未寫入資料庫，未下載圖片，未做每月爬蟲。")
lines.append("")
lines.append("本輪把資料庫裡全部商標與註冊持有人跑完，最後只交三類名單：可用、不可用、需要人工審查。")
lines.append("")
lines.append("## 覆蓋範圍")
lines.append("")
lines.append("| 項目 | 數量 |")
lines.append("|------|------|")
lines.append("| 註冊產品 | 8,407 |")
lines.append("| 有商標的品牌 | 2,107 |")
lines.append("| 無商標產品 | 1,435 |")
lines.append("| 註冊持有人 | 365 |")
lines.append("| 產品數 ≥ 5 的品牌（逐個搜官網並抽頁） | 282 |")
lines.append("| 產品數 < 5 的長尾品牌（按持有人官網歸類，顯眼品牌另核） | 1,825 |")
lines.append("")
lines.append("核對規則：")
lines.append("")
lines.append("1. 官方品牌／公司網站或授權直營網店能打開，並且有可對上資料庫記錄的產品目錄或詳情頁：可用。")
lines.append("2. 找不到官網、網站失效、403／500、建置中、只有公司介紹沒有產品目錄：不可用。")
lines.append("3. 有目錄但對不上樣本、沒印 HKC、多持有人、代理與持有人關係不清、同名註冊衝突：需要人工審查。")
lines.append("")
lines.append("萬寧、屈臣氏、HKTVmall、惠康、百佳只作零售渠道，不當作品牌官方來源。第三方資料庫如 tcmhongkong.com 不作官方來源。")
lines.append("")

bc = Counter(r["status"] for r in brands)
hc = Counter(r["status"] for r in holders)
audited = [r for r in brands if r.get("source") == "audited"]
ac = Counter(r["status"] for r in audited)
lines.append("## 總數")
lines.append("")
lines.append("| 類別 | 可用 | 不可用 | 需要人工審查 | 合計 |")
lines.append("|------|------|--------|--------------|------|")
lines.append(f"| 全部品牌 | {bc['可用']} | {bc['不可用']} | {bc['需要人工審查']} | {len(brands)} |")
lines.append(f"| 其中產品數 ≥ 5（逐個核對） | {ac['可用']} | {ac['不可用']} | {ac['需要人工審查']} | {len(audited)} |")
lines.append(f"| 註冊持有人 | {hc['可用']} | {hc['不可用']} | {hc['需要人工審查']} | {len(holders)} |")
lines.append("")
lines.append("產品數 ≥ 5 的 282 個品牌已逐個搜尋官方網站，並盡量打開產品或目錄頁。長尾品牌若持有人官網可用，先列入需要人工審查，因為該商標本身未逐頁核對。")
lines.append("")
ub = [r for r in brands if r["status"] == "可用"]
uh = [r for r in holders if r["status"] == "可用"]
lines.append("## 可用來源（精簡）")
lines.append("")
lines.append(f"目前標為 **可用** 的品牌 **{len(ub)}** 個、持有人 **{len(uh)}** 個。完整表見同目錄 **`2026-12-29-phase3-usable-only.md`**，JSON 見 `data/brand_results/usable_sources.json`。")
lines.append("")
lines.append("### 可用品牌一覽")
lines.append("")
lines.append("| 品牌 | 產品數 | 網址 |")
lines.append("|------|--------|------|")
for r in sorted(ub, key=lambda x: (-x["count"], x["brand"])):
    lines.append(f"| {r['brand']} | {r['count']} | {r.get('url') or '—'} |")
lines.append("")

# Retail channels
lines.append("## 零售渠道（上一輪）")
lines.append("")
lines.append("| 渠道 | 結論 |")
lines.append("|------|------|")
lines.append("| 萬寧 | 部分完成。多數抽樣頁有 HKC，但審計瀏覽器 403。 |")
lines.append("| 屈臣氏 | 部分完成。部分商品頁可讀，訪問與 robots 有限制。 |")
lines.append("| HKTVmall | 部分完成。商品頁常有編號，但不一定在標題。 |")
lines.append("| 惠康 | 完成抽樣。商品頁幾乎沒有註冊編號。 |")
lines.append("| 百佳 / PNS | 部分完成。抽樣頁未見註冊編號。 |")
lines.append("| 華潤堂 | 不可用。2024 年 11 月已結束實體與網店。 |")
lines.append("")

for status in STATUS:
    rows = [r for r in brands if r["status"] == status]
    rows.sort(key=lambda r: (-r["count"], r["brand"]))
    major = [r for r in rows if r["count"] >= 5]
    minor = [r for r in rows if r["count"] < 5]
    lines.append(f"## {status}品牌")
    lines.append("")
    lines.append(f"共 {len(rows)} 個。其中產品數 ≥ 5 的 {len(major)} 個，長尾 {len(minor)} 個。")
    lines.append("")
    lines.append("### 產品數 ≥ 5")
    lines.append("")
    lines.append("| 品牌 | 產品數 | 主要持有人 | 網址 | 備註 |")
    lines.append("|------|--------|------------|------|------|")
    for r in major:
        lines.append(brand_line(r))
    lines.append("")
    lines.append("### 長尾品牌（產品數 < 5）")
    lines.append("")
    if not minor:
        lines.append("無。")
    else:
        from collections import defaultdict
        grouped = defaultdict(list)
        for r in minor:
            brand_holders = r.get("holders") or []
            primary = brand_holders[0][0] if brand_holders else "(無持有人)"
            grouped[primary].append(r)
        lines.append("長尾品牌按主要持有人歸組。每個品牌名稱後面括號是產品數。")
        lines.append("")
        for holder, items in sorted(grouped.items(), key=lambda kv: -sum(x["count"] for x in kv[1])):
            names = "、".join(f"{x['brand']}({x['count']})" for x in sorted(items, key=lambda x: (-x["count"], x["brand"])))
            lines.append(f"- **{holder}**（{len(items)} 個品牌）：{names}")
        lines.append("")
    lines.append("")

for status in STATUS:
    rows = [r for r in holders if r["status"] == status]
    rows.sort(key=lambda r: (-r["count"], r["holder"]))
    lines.append(f"## {status}持有人")
    lines.append("")
    lines.append(f"共 {len(rows)} 個。")
    lines.append("")
    lines.append("| 持有人 | 產品數 | 網址 | 備註 |")
    lines.append("|--------|--------|------|------|")
    for r in rows:
        lines.append(holder_line(r))
    lines.append("")

lines.append("## 無商標產品")
lines.append("")
lines.append(f"共 {no_tm['count']} 條，分屬 {len(no_tm['holders'])} 個持有人。按持有人官網狀態歸類。")
lines.append("")
lines.append("| 持有人 | 產品數 | 狀態 | 網址 |")
lines.append("|--------|--------|------|------|")
for r in no_tm["holders"]:
    lines.append(f"| {r['holder']} | {r['count']} | {r['status']} | {r.get('url') or '—'} |")
lines.append("")
lines.append("無商標產品不能靠品牌名搜官網，後續只能按持有人與產品名對照。")
lines.append("")
lines.append("## 使用這份名單時要注意")
lines.append("")
lines.append("- 「可用」只表示官方產品頁能打開並可對照，不代表已完成全庫逐條核實。")
lines.append("- 頁面沒有 HKC 時，仍要走名稱、商標、持有人、劑型、包裝、成分對照，不能自動標成已核實。")
lines.append("- 同仁堂、泉昌、同仁堂國藥是不同持有人，不能混用產品頁。")
lines.append("- 百草堂(香港)中草藥製造商與百草堂有限公司不是同一間。")
lines.append("- 每月爬蟲已取消。本輪沒有改網站功能，也沒有寫資料庫。")
lines.append("")

out = ROOT / "docs" / "superpowers" / "specs" / "2026-12-29-phase3-brand-master-list.md"
out.write_text("\n".join(lines), encoding="utf-8")
print(out)
print("chars", out.stat().st_size)
print("usable brands", bc["可用"], "unusable", bc["不可用"], "review", bc["需要人工審查"])
