# 資料模型（對應前端顯示欄位）

主鍵：`pcmNo`（同 MongoDB `_id`）。

| 前端顯示 | 文件路徑 | 現階段來源 |
|----------|-----------|------------|
| 名稱 | `display.name` | 官方 CSV「產品名稱」 |
| 註冊編號 | `pcmNo` | 官方 CSV「編號」 |
| 劑型 | `display.dosageForm` | 官方 CSV「劑型」 |
| 成分 | `display.ingredients` | 官方 CSV「標籤顯示的有效成分」 |
| 商標文字 | `display.trademark` | 官方 CSV「商標文字」 |
| 註冊持有人 | `display.regHolder` | 官方 CSV「註冊持有人/申請人」 |
| 包裝規格 | `display.packings[]` | 官方 CSV「包裝規格」 |
| 藥效 | `display.efficacy` | 平台固定聲明（僅供參考），不採用網店宣傳句 |
| 禁忌症 | `display.contraindications` | 爬蟲 |
| 免責聲明 | `display.precautions` | 萬寧 `disclaimers` |
| 儲存方式 | `display.storage` | 萬寧 `storage` |
| 圖片 | `display.images[]` | 萬寧 `media_gallery` |

每個可翻譯文字欄位為 `{ zh, en, sc, source }`。`zh` 用繁中 CSV，`en` 用英文 CSV。簡中 CSV 的產品欄位與繁中相同，所以 `sc` 由繁中轉成簡體（`zhconv`）。官方資料來源：`search-results-download_*.csv`。爬蟲寫入時請設定 `source`，勿覆蓋 `source: "official"` 的官方欄位。CSV 另有「只供出口用途」(E) 和「製造商牌照狀態」(R) 兩欄狀態碼，不是製造商名稱，頁面不顯示。

## 官方同步狀態

| 欄位 | 用途 |
|------|------|
| `official.status` | `active` 仍在最新官方名單；`missing` 已不在最新官方名單 |
| `official.lastSeenAt` | 最近一次在官方 XML 出現的時間 |
| `official.contentHash` | 官方欄位指紋 |
| `official.importedAt` | 最近一次成功同步時間 |
| `official.format` | 日常同步寫入 `xml` |

變更紀錄寫入集合 `pcm_official_changes`。官方日常來源改為英文和繁體 XML。簡體官方欄位由繁體轉成簡體。
