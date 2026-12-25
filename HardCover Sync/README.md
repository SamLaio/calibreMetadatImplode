# Hardcover Sync

版本：**0.4.0.4**；原作者：**Juan York**；授權：GPL v3；最低 calibre：**7.7.0**。基於上游 **0.4.0** 的第四次本倉庫修訂。

## 用途

與 Hardcover 同步清單、評分、書評、閱讀狀態、筆記與引文，並可從書籍內文擷取 ISBN。

## 安裝與使用

1. 下載 [Hardcover Sync-zh_TW-release.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/Hardcover.Sync-zh_TW-release.zip)，不必解壓縮。
2. 在 calibre「偏好設定 → 外掛 → 從檔案載入外掛」安裝並重新啟動。
3. 在「偏好設定 → 外掛」搜尋 Hardcover Sync，按「設定外掛」，填入 Hardcover API 金鑰。若已在 Hardcover 書目外掛設定金鑰，可留空沿用。初次使用先保留每分鐘請求上限，取消勾選「自動將欄位變更上傳至 Hardcover」。
4. 在「偏好設定 → 工具列與選單」加入 Hardcover Sync。首次使用時確認目前書庫的自訂欄位。若欄位尚未顯示，重新啟動 calibre。
5. 選一本有 ISBN 的書，核對連結的書名及版本後，先從 Hardcover 下載資料，確認本機欄位符合預期。要由本機更新網站時再執行上傳。開啟自動上傳後，修改評分、書評、狀態、筆記或引文都可能更新遠端資料。

從 0.4.0.2 或 0.4.0.3 升級時，直接安裝 0.4.0.4 即可，無須先移除舊版。重新啟動 calibre 後，在「偏好設定 → 外掛」搜尋 Hardcover Sync，確認版號為 0.4.0.4。

若舊安裝出現兩個 Goodreads Sync，先核對並移除誤標為 HardCover 的 **Goodreads Sync 1.16.11**，再安裝真正的 Hardcover Sync。勿將兩個服務的帳號或 API 金鑰混用。

此外掛直接提供中文，不依賴「正體中文補強」外掛。

![Hardcover Sync 操作畫面](./docs/images/interface.png)

Hardcover Sync 設定。先填 API 金鑰，再決定請求上限與是否自動上傳。

## 確認自訂欄位

使用正體中文介面時，外掛會在啟動或切換書庫時檢查欄位。新欄位採用中文標題。既有欄位須符合下表的查詢名稱、原始英文標題及欄位類型，才會更新標題。大小寫和空白必須完全一致。若其他自訂欄位已用相同中文標題，則保留英文名稱。

每個書庫會記住已中文化的欄位。之後即使手動改回預設英文標題，外掛也會保留你的選擇。首次檢查前若標題恰好與預設英文完全相同，外掛會視為預設值。

| 查詢名稱 | 原始英文標題 | 中文標題 |
| --- | --- | --- |
| `#hardcover_lists` | Hardcover Lists | Hardcover 書單 |
| `#hc_rating` | Rating | Hardcover 評分 |
| `#review` | Review | 書評 |
| `#hc_status` | Status | 閱讀狀態 |
| `#hc_notes` | Notes | 筆記 |
| `#hc_quotes` | Quotes | 摘錄 |

1. 更新外掛並重啟 calibre。若收到欄位更新提示後仍看到舊標題，再重啟一次。
2. 在「偏好設定 → 自訂欄位」核對六個欄位。若要自訂名稱，編輯「欄位標題」並套用，保留原查詢名稱。
3. 選取多本書並開啟「編輯中繼資料 → 自訂中繼資料」，確認書單、評分與閱讀狀態。只想查看時按「取消」。

![批次編輯視窗中的閱讀狀態、Hardcover 書單和 Hardcover 評分](./docs/images/bulk-columns.png)

「Hardcover 評分」與 calibre 內建的「評分」分開顯示。標題會存入書庫，切換介面語言後仍會保留。舊式單值書單會保留原資料，外掛只會將書單寫入可儲存多個值的文字欄位。

## 本倉庫修改

- 修正更新器檢查新安裝包時讀到舊版號，導致拒絕安裝的問題。
- 採用上游 GitHub 0.4.0，保留 ISBN 版本連結與 API 錯誤提示；提供 178 個訊息目錄項目及三種正體中文語系名稱。
- 維持上游 `hardcover_sync` 名稱空間、API 欄位與設定鍵，與 Goodreads Sync 可同時安裝。
- 原本名為 `HardCover Sync.zip` 的檔案其實是 Goodreads Sync 1.16.11。本專案沒有把那包舊 Goodreads 程式當作 Hardcover 發行。
- 驗證獨立載入、中文設定頁、API 金鑰／限流／自動上傳設定儲存，以及與 Goodreads Sync 共存。

完整修訂內容見[更新紀錄](./CHANGELOG.md)。

## 來源

[原始專案／討論串](https://github.com/jojuyo/calibre-hardcover-sync-plugin)。匯入日期：2026-11-09。

本版來源：[上游 0.4.0 發行頁](https://github.com/jojuyo/calibre-hardcover-sync-plugin/releases/tag/hardcover-sync-0.4.0)。先前 0.3.1.1 使用 calibre 官方外掛索引的 0.3.1。

## 測試與限制

0.4.0.1 在 Windows、calibre 9.18.0 通過 9 項測試：外掛載入、設定保存、Qt 選擇視窗、ISBN 與 Hardcover 識別碼寫入測試書庫、模擬 API 成功及錯誤回應，以及翻譯格式與語系別名。

已使用本機儲存的 API 金鑰，在 calibre 9.18.0 成功驗證帳號並讀取真實清單、評分、閱讀狀態及書評；未執行遠端寫入或日常書庫回寫。

同步會變更書庫或遠端資料，請先備份並核對方向。自動化測試使用獨立設定與測試書庫並封鎖網路；另有真實帳號唯讀測試，尚未驗收雙向遠端寫入與所有主視窗操作。

```powershell
$env:CALIBRE_CONFIG_DIRECTORY = Join-Path $PWD 'dist/standalone-qa/config'
$env:QT_QPA_PLATFORM = 'offscreen'
calibre-debug -e "HardCover Sync/tests/test_hardcover_sync.py"
calibre-debug -e "HardCover Sync/tests/test_040_compatibility.py"
python -B "HardCover Sync/tests/test_catalog.py"
```

Windows 注意：若 `HardCover Sync` 與 `Hardcover Sync` 兩筆紀錄指向同一檔案，不要直接刪除其中一個安裝包。先關閉 calibre 並備份設定，再清除舊大小寫名稱的重複登記，保留新版 ZIP 與帳號資料。

2026-11-22 的 0.4.0.2 在 Windows、calibre 9.19 重現並修正首次欄位確認期間關閉／切換書庫後仍還原快取的錯誤。13 項隔離測試通過；原生主視窗在舊版重現相同例外，新版提前關閉與正常確認兩種流程均無例外。未使用正式書庫或執行遠端寫入。新增測試為 `tests/test_initialization_lifecycle.py` 與 `tests/test_gui_shutdown.py`；後者需先在新的 `dist/` 設定目錄安裝 ZIP。
