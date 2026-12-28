# 把網站部署到 Azure App Service

本機開發仍用 Express（port 5000）+ Vue Vite（port 5173）。  
正式環境用 **一個** Azure App Service：同一個網址同時提供網頁和 `/api`。

資料庫繼續用現有的 Azure Cosmos DB，不必重建。

第一次上線包含：首頁、分類、搜尋、產品詳情。  
以圖搜圖依賴本機 OCR，這次先不上；之後再另外部署。

## 你需要準備

- Azure 帳號（可用 Azure for Students）
- 已能在本機連上的 Cosmos DB
- GitHub 倉庫 `Yz-1025/FYP-CPM`，分支 `official-sync`
- Cosmos **Primary connection string**（Portal → Cosmos 帳戶 → Connection strings）

連線字串只放在 Azure 應用程式設定裡，不要寫進程式或 commit。

## 1. 建立 App Service

1. 打開 [Azure Portal](https://portal.azure.com)，用你的帳號登入。
2. 搜尋 **App Services** → **Create** → **Web App**。
3. 建議填寫：
   - **Subscription**：你的學生訂閱
   - **Resource group**：可與 Cosmos 同一個，例如 `rg-fyp-cpm`
   - **Name**：全域唯一，例如 `fyp-cpm-你的縮寫`  
     網址會是 `https://<Name>.azurewebsites.net`
   - **Publish**：Code
   - **Runtime stack**：Node 22 LTS
   - **Operating System**：Linux
   - **Region**：與 Cosmos 相同或接近，例如 East Asia
   - **Pricing plan**：先選 Free F1 或 Basic B1（F1 較省，但可能休眠、建置較慢）
4. **Review + create** → **Create**。等到部署完成，按 **Go to resource**。

## 2. 設定應用程式設定

在 App Service 左側打開 **Settings** → **Environment variables**（舊介面叫 **Configuration**）。

新增：

| Name | Value |
|------|--------|
| `COSMOS_CONNECTION_STRING` | 從 Cosmos 複製的 Primary connection string |
| `MONGODB_DB_NAME` | `hk_cpm` |
| `MONGODB_COLLECTION` | `cpm_products` |
| `NODE_ENV` | `production` |
| `SCM_DO_BUILD_DURING_DEPLOYMENT` | `true` |

不要手動設 `PORT`。Azure 會自己注入。

按 **Apply** / **Save**。網站會重啟。

## 3. 讓 Cosmos 接受 Azure 的連線

1. 打開 Cosmos DB 帳戶 → **Networking** / **Firewall**。
2. 勾選 **Allow Azure services and resources to access this account**（或同等選項）。
3. 儲存。

本機開發仍要保留你目前的家用 IP。

## 4. 從 GitHub 部署

1. 回到 App Service → **Deployment** → **Deployment Center**。
2. **Source** 選 **GitHub**，授權後選擇：
   - Organization / User：`Yz-1025`
   - Repository：`FYP-CPM`
   - Branch：`official-sync`
3. 儲存。Azure 會開始建置：安裝前端、打包 Vue、安裝後端、執行 `npm start`。
4. 打開 **Deployment Center** 的記錄，等到狀態成功。

若啟動失敗，到 **Monitoring** → **Log stream** 看錯誤。常見原因：連線字串貼錯、Cosmos 防火牆未允許 Azure、分支選成 `main`（`main` 還沒有這次的上線設定）。

## 5. 檢查網站

瀏覽器打開：

- `https://<你的應用名稱>.azurewebsites.net/api/cpm/health`  
  應看到 `{"ok":true}`
- `https://<你的應用名稱>.azurewebsites.net/CPM/zh`  
  應看到首頁，並能搜尋、打開產品頁。

重新整理產品詳情頁，不應出現 404。這表示前端路由已交回 `index.html`。

## 6. 之後改 UI 怎麼再上線

1. 本機改前端，確認 `npm run dev` 正常。
2. commit 並 push 到 `official-sync`。
3. Deployment Center 會自動再部署。也可在該頁按 **Sync**。

## 本機如何模擬正式環境

```powershell
cd C:\Users\yz\Desktop\FYP\frontend
npm install
npm run build

cd C:\Users\yz\Desktop\FYP\backend
npm install
$env:NODE_ENV="production"
npm start
```

然後打開 `http://localhost:5000/CPM/zh`。  
本機開發請繼續分開跑 backend `npm start` 與 frontend `npm run dev`。
