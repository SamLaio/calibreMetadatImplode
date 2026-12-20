# Goodreads

從 Goodreads 下載書籍中繼資料與封面，於 calibre「下載中繼資料」中使用。

## 來源與版本

- 匯入來源：使用者提供的已安裝 `Goodreads.zip`，原始版本 1.10.0。
- 作者：Grant Drake；保留原始 GPL v3 宣告與翻譯資源。
- 本倉庫修正版：1.10.1.1，最低 calibre 宣告沿用 2.0.0；未在舊版實測。
- 上游來源：[kiwidude68/calibre_plugins 的 Goodreads 外掛](https://github.com/kiwidude68/calibre_plugins/tree/eebb28bb23bce7d57606ff2084ff1d5edd2bf37a/goodreads)。
- 原始說明與歷史保留於 `src/README.md`、`src/CHANGELOG.md`。

Goodreads 1.10.1.1 辨識空白或受限回應，逾時或伺服器暫時失敗時逐次延長等待，保留本地比對與三次請求上限。上游基準為 1.10.1。無法使用的回應可能寫入暫存 HTML，分享除錯資料前請先檢查內容。

## 本地修正

- 書名與作者須符合全部有效詞，避免只命中一個詞或詞的一部分就接受錯書。
- ISBN／ASIN 搜尋結果須與詳細頁識別碼吻合；不吻合或查詢失敗時，可改用書名與作者搜尋。
- 依指定書籍及其引用取得系列、作品資料，避免混用頁面中其他書籍的節點。
- 封面回應未提供 `Content-Length` 時仍可使用；保留過小圖片的排除規則。
- ISBN-13 為空時使用 ISBN-10；缺少作品日期時使用版本出版日期。
- 沒有評分或票數時不產生無效識別碼；修正錯誤頁訊息的節點處理。
- 缺少書籍 JSON 時最多請求三次，重試前分別等待一秒、兩秒；傳遞呼叫端指定的連線逾時。

本版收錄於[整合發行 v1.3.52](https://github.com/SamLaio/calibreMetadatImplode/releases/tag/v1.3.52)。

## 安裝與設定

1. 下載 [Goodreads.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/Goodreads.zip)，從「偏好設定 → 外掛 → 從檔案載入外掛」安裝並重啟 calibre。
2. 到「偏好設定 → 下載詮釋資料」啟用 Goodreads，選取來源後開啟設定。只保留想從 Goodreads 更新的欄位。例如要沿用原有標籤，就取消勾選「標籤」。
3. 若要把多個英文類型歸在同一個標籤，開啟「篩選類型並對應至 calibre 標籤」，在表格右欄指定同一個名稱。需要手上這個版本的出版日期時，取消勾選「使用首次出版日期」。

![Goodreads 操作畫面](./docs/images/interface.png)

Goodreads 書目來源設定。上方勾選下載欄位，中間設定類型與標籤的對應，下方調整作者和出版日期。

## 查詢一本書

選取一本書，開啟「編輯詮釋資料」，核對 ISBN 或 Goodreads 識別碼，再下載詮釋資料。從結果中比對書名、作者、語言和版次，確認後才套用。若找到其他版本，先檢查是否留有指向其他書目的識別碼。

這支外掛負責下載書目與封面。若要連結帳號或同步書架，請使用 [Goodreads Sync](../Goodreads%20Sync/README.md)。

## 驗證

離線回歸檢查：

```powershell
calibre-debug -e "Goodreads/tests/test_goodreads.py"
```

本版通過 9 組離線回歸測試。舊版曾以《61 Hours》（Goodreads ID：6977769）實際驗證詳細頁、系列與封面解析。網站結構或存取限制變動仍可能影響下載；未測試 calibre 圖形介面安裝與所有舊版相容性。
