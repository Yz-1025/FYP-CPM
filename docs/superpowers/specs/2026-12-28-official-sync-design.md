# 官方名單每日同步

日期：2026-12-28

## 目的

用香港中醫藥管理委員會的官方註冊名單，每天自動更新現有資料庫。網站繼續使用現有 Vue、Express 和 Azure Cosmos DB for MongoDB，不重建整個系統。

這一期只做官方同步。搜尋、圖片補充、OCR、圖像比對和 UI 重設計之後再分開做。

## 已確認的決定

- 每日來源改用官方 XML，不再以網站匯出 CSV 作為日常同步來源。
- 官方可下載名單只有英文和繁體。簡體官方欄位由繁體轉成簡體。
- 官方欄位變更自動寫入，並留下變更紀錄。
- 從最新官方名單消失的註冊保留在資料庫，並標示為已不在最新官方名單。
- 本機下載的 XML 和 CSV 保留 30 天，超過就自動刪除。
- 同步先在這台 Windows 電腦每天跑一次。程式之後可以搬到 Azure。
- 現有 CSV 匯入先留作後備。

## 官方來源

DATA.GOV.HK 提供機器可讀 XML：

- 英文：`https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_en.xml`
- 繁體：`https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_tc.xml`

2026-12-28 核對時，兩份 XML 各有 8,398 條，以 `pcmNo` 對應。`list_of_pcm_sc.xml` 不存在。中醫藥管理委員會網站有簡體介面，但沒有簡體 XML。

XML 每筆包含產品名稱、商標、註冊持有人、註冊編號、首次發出日期、劑型、有效成分和包裝規格。英文成分欄常為 `ONLY DISPLAYED IN CHINESE VERSION`，成分以繁體為準。

不採用第三方轉售 API，也不以爬取名單網頁作為日常來源。

## 架構

每日同步只更新官方註冊資料。圖片、藥效、禁忌、儲存方式和來源連結這些補充欄位不被覆蓋。

```mermaid
flowchart LR
  XML_EN[官方英文 XML]
  XML_TC[官方繁體 XML]
  Job[每日同步程式]
  Diff[以 pcmNo 比對]
  DB[(Cosmos DB)]
  Audit[(變更紀錄)]
  Log[執行日誌]

  XML_EN --> Job
  XML_TC --> Job
  Job --> Diff
  Diff --> DB
  Diff --> Audit
  Job --> Log
```

流程：

1. 下載英文和繁體官方 XML，存到 `data/official/YYYY-MM-DD/`。
2. 用 `pcmNo` 合併中英欄位。
3. 簡體官方欄位由繁體轉成簡體。
4. 和資料庫現有紀錄比對。
5. 新編號新增；已有編號只更新官方欄位；名單中消失的編號保留，並標示為已不在最新官方名單。
6. 每次變更寫入變更紀錄。
7. 下載失敗、兩份 XML 條數不一致、或解析失敗時，整次同步停止，不寫入半套資料。
8. 同步結束後，刪除專案 `data/official/` 裡超過 30 天的 XML 和 CSV。不刪除 `Downloads` 或其他資料夾裡的檔案。

## 資料

產品仍以 `pcmNo` 為主鍵，並作為 MongoDB `_id`。官方顯示欄位繼續放在 `display`：

- `display.name`
- `display.trademark`
- `display.dosageForm`
- `display.ingredients`
- `display.regHolder`
- `display.packings`

每個可翻譯文字欄位仍為 `{ zh, en, sc, source }`，官方欄位的 `source` 為 `official`。

每筆產品增加這些官方狀態欄位：

| 欄位 | 用途 |
|------|------|
| `official.status` | `active` 表示仍在最新名單；`missing` 表示已不在最新官方名單 |
| `official.lastSeenAt` | 最近一次在官方 XML 出現的時間 |
| `official.contentHash` | 官方欄位指紋，用來判斷有沒有變更 |
| `official.importedAt` | 最近一次成功同步時間 |
| `official.source` | 官方來源說明 |
| `official.format` | 這一期寫入 `xml` |

同步規則：

1. XML 裡有、資料庫沒有：新增產品，狀態為 `active`。補充欄位先留空。
2. 兩邊都有、官方欄位有變：只更新官方欄位，狀態維持或改回 `active`。
3. 兩邊都有、官方欄位沒變：只更新 `lastSeenAt`。
4. 資料庫有、XML 沒有：不刪除，改成 `missing`。之後若重新出現，改回 `active`。
5. 圖片、藥效、禁忌、儲存方式、來源連結一律不覆蓋。

變更紀錄另開集合 `pcm_official_changes`。每筆包含：

- `pcmNo`
- 變更類型：`added`、`updated`、`missing`、`restored`
- 變更前後的官方欄位
- 同步時間

資料庫裡的產品和變更紀錄不因 30 天檔案期限刪除。

## 執行、錯誤處理與測試

同步程式放在現有 `scripts`，用 Python 執行，和現有匯入腳本共用環境。每天由 Windows 工作排程器啟動一次。

執行順序：

1. 下載兩份官方 XML，存進 `data/official/YYYY-MM-DD/`。
2. 檢查兩份檔都能解析，且 `pcmNo` 數量一致、一一對得上。
3. 計算每筆官方欄位指紋，和資料庫比對。
4. 分批寫入 Cosmos DB。遇到 429 就等待後重試，沿用現有匯入的做法。
5. 寫入變更紀錄和本次執行結果。
6. 刪除 `data/official/` 裡超過 30 天的 XML 和 CSV。

失敗時：

- 下載失敗、XML 損壞、中英條數不一致：整次停止，資料庫保持原樣。
- 寫入中途失敗：已成功寫入的批次保留，日誌記下停在哪一筆。下次重跑會從完整 XML 再比對，不會重複新增。
- 同一天重跑是安全的：沒有變更就只更新時間，不重複寫變更紀錄。

日誌至少記下：開始和結束時間、下載是否成功、新增 / 更新 / 消失 / 重新出現的數量、失敗原因。

測試：

- 用一小份樣例 XML，確認新增、更新、消失、重新出現都正確。
- 確認爬蟲寫入的圖片和補充欄位不會被同步清掉。
- 確認簡體欄位由繁體轉出。
- 確認 `data/official/` 裡超過 30 天的下載檔會被刪，未滿 30 天的會留下。
- 確認下載失敗時資料庫不被改動。

第一次正式同步前，先備份現有資料庫。

## 這一期不做的事

- 不改搜尋、分類、詳情頁版面。
- 後端產品 API 回傳 `official.status`，方便之後顯示。這一期不在頁面上顯示「已不在最新官方名單」。
- 不部署到 Azure。
- 不自動下載網站 CSV。若把 CSV 放進 `data/official/`，同樣適用 30 天刪除規則。
- 不更新圖片或其他補充資料。

## 之後可寫進報告的要點

- 官方日常來源是 XML，不是網頁爬蟲。
- 官方機器可讀名單只有英文和繁體；簡體由繁體轉換。
- 以 `pcmNo` 比對，避免重複紀錄。
- 消失的註冊保留並標示，方便追溯。
- 官方欄位和補充欄位分開更新。
- 下載檔只保留 30 天；變更歷史留在資料庫。
