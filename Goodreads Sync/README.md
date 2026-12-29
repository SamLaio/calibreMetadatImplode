# Goodreads Sync

本倉庫版 **1.17.8.1** 以 Grant Drake 的 [Goodreads Sync 1.17.8](https://github.com/kiwidude68/calibre_plugins/releases/tag/goodreads_sync-1.17.8) 為基準，採 GPL v3 授權，最低支援 calibre 5.0.0。

## 用途

在 calibre 與 Goodreads 之間同步書架、標籤、評分、書評與閱讀日期。也可從 calibre 的自訂欄位把頁碼或已讀百分比傳到 Goodreads。外掛不會自動讀取閱讀器中的位置。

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

### 新增書架

在外掛設定按「新增書架」，輸入書架名稱，勾選需要的選項後按「確定」就會在 Goodreads 建立書架。一般分類可先全部留空。

![建立 Goodreads 書架時的三個選項](./docs/images/add-shelf.png)

「互斥」限制一本書只能放在一個互斥書架。「可排序」讓你自行排列書籍。「置頂」會將書架放在個人檔案頂端，限一個書架。

### 上傳閱讀進度

1. 在外掛設定的「可同步的自訂欄位」中，替「閱讀進度欄位」選取數值欄位。若記錄的是頁碼，請取消勾選「閱讀進度使用已讀百分比」，按「確定」儲存。
2. 以讀到第 120 頁為例，在書籍的進度欄填入 120。選取已連結的書籍，開啟「Goodreads Sync → 更新閱讀進度」，核對進度及書架。頁碼達 100 頁不會被當成已讀完。
3. 「備註」的內容會傳到 Goodreads，請勿填入私人筆記。按「更新進度」後，到 Goodreads 查看頁碼和備註。進度為 0 也可傳送。

## 本倉庫修改

- 整合上游的閱讀進度與備註修正，複製書架評分時保留半星。
- 補齊正體中文書架選項，保留 `zh_Hant`、`zh_Hant_TW` 別名、內部設定鍵及書架動作值。
- 保留空白評分與錯誤回應的處理。

## 來源

[上游原始碼](https://github.com/kiwidude68/calibre_plugins/tree/a6275430d4908f4538b5bb61ac670ca5a9ed6a2d/goodreads_sync) · [MobileRead 討論串](https://www.mobileread.com/forums/showthread.php?t=123281)

## 測試與限制

同步會變更書庫或遠端資料，請先備份並核對方向。測試使用獨立設定與測試書庫、封鎖網路，未以真實帳號驗收完整遠端同步。

```powershell
$env:CALIBRE_CONFIG_DIRECTORY = Join-Path $PWD 'dist/standalone-qa/config'
$env:CALIBRE_OVERRIDE_LANG = 'zh_TW'
$env:QT_QPA_PLATFORM = 'offscreen'
calibre-debug -e "Goodreads Sync/tests/test_goodreads_sync.py"
python -B "Goodreads Sync/tests/test_catalog.py"
```
