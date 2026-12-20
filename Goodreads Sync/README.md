# Goodreads Sync

版本：**1.17.7.1**；原作者：**Grant Drake**；授權：GPL v3；最低 calibre：**5.0.0**。基於上游 **1.17.7**，本倉庫負責正體中文與下列修訂。

## 用途

在 calibre 與 Goodreads 之間同步書架、標籤、評分、書評與閱讀日期。閱讀狀態可由書架對應；不提供正文閱讀位置或已讀百分比同步。

本版收錄於[整合發行 v1.3.52](https://github.com/SamLaio/calibreMetadatImplode/releases/tag/v1.3.52)。

## 安裝與使用

1. 下載 [Goodreads Sync-zh_TW-release.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/Goodreads.Sync-zh_TW-release.zip)，不必解壓縮。
2. 在 calibre「偏好設定 → 外掛 → 從檔案載入外掛」安裝並重新啟動。
3. 在「偏好設定 → 工具列與選單」加入 Goodreads Sync，再由「偏好設定 → 外掛」選取它，按「設定外掛」。
4. 新增使用者設定檔，按「授權外掛存取 Goodreads」。在瀏覽器登入正確帳號並按 Allow access，回到 calibre 再確認授權。
5. 選取要處理的書架，分別檢查「加入書架」和「從書架同步」的動作。只想下載閱讀狀態時，先設定從書架同步時要寫入的本機欄位，不要啟用上傳評分或書評。
6. 先選一本有 ISBN 的書，核對連結的 Goodreads 版本。「加入書架」會變更網站上的書架。「從書架同步」會依設定更新已連結的本機書籍。核對一本的結果後再批次操作。

選擇「連結至 Goodreads」後，可從比對清單查看平均評分、評分數與書評數。網站目前限制自動讀取版本頁，因此暫時隱藏切換版本按鈕。可拖放正確的 Goodreads 書籍網址到清單。

![書名與作者比對結果中的評分欄](./docs/images/ratings.png)

以測試書籍示範兩個版本的評分與書評數。

此外掛直接提供中文，不依賴「正體中文補強」外掛。

![Goodreads Sync 操作畫面](./docs/images/interface.png)

Goodreads Sync 的使用者、書架和欄位設定。圖中為尚未連結書架的範例設定檔。

## 本倉庫修改

- 以本機原版 1.17.6 匯入，保留原作者、GPL v3 宣告、內部設定鍵與同步流程。
- 直接加入 319 個訊息目錄項目，含正體中文與 `zh_Hant`、`zh_Hant_TW` 別名；ISBN、品牌與快捷鍵等識別文字保留。
- 保留原有的自訂欄位建立 helper 與核心同步流程。
- 驗證中文設定頁、使用者資料與設定儲存、欄位 helper，以及 ADD／REMOVE 內部選項值。

## 來源

[原始專案／討論串](https://github.com/kiwidude68/calibre_plugins/tree/867f04ec02a02777c5d527222ca82f4f47ee9859/goodreads_sync)。匯入日期：2026-11-09。

本機原安裝包 SHA-256：`ba868d409f40f5682999c384d5ba70e05c32b82f084ff9615ae02a74176d2129`。

## 測試與限制

Windows、calibre 9.20.0 已通過設定頁、版本與相關功能測試；翻譯目錄另核對格式佔位符及三種語系別名。

同步會變更書庫或遠端資料，請先備份並核對方向。測試使用獨立設定與測試書庫、封鎖網路，未以真實帳號驗收完整遠端同步。

```powershell
$env:CALIBRE_CONFIG_DIRECTORY = Join-Path $PWD 'dist/standalone-qa/config'
$env:QT_QPA_PLATFORM = 'offscreen'
calibre-debug -e "Goodreads Sync/tests/test_goodreads_sync.py"
python -B "Goodreads Sync/tests/test_catalog.py"
```
