# 正體中文補強（Traditional Chinese Supplement）

版本：**1.3.0**；作者：**SamLiao & Codex**；授權：GPL v3；最低 calibre：**9.17.0**。本倉庫自行開發。

## 用途與支援範圍

在 calibre 主視窗與電子書編輯器中，自動補譯英文和簡體中文，並以臺灣慣用的正體中文修訂部分官方譯文。外掛沒有獨立設定頁或工具列按鈕。

- 主視窗與偏好設定涵蓋書籍資料夾、書籍詳細資料、書架、搜尋、自訂欄位、中繼資料、儲存範本、工具列、快捷鍵與部分微調說明。快捷鍵可依中文名稱、原文或按鍵組合搜尋。
- 「修整書籍」會說明各項操作，並在結果報告中列出精簡後的字型大小。書籍簡介頁列出書名、作者、標籤等資訊，與封面分開處理。
- 編輯器涵蓋目錄、無障礙、拼字、文法、分頁、搜尋、語音朗讀與書籍檢查。支援 calibre 9.19 的 Stylelint 和 9.20 的 kgcss 檢查訊息。
- 保留 KFX、簡繁轉換、EPUBCheck、XTC、Goodreads、FictionDB、databazeknih、DeACSM、DeDRM、LCPL、Open With、EpubSplit 等外掛的指定介面翻譯。

1.3.0 版依 calibre 9.20 的正體中文主訊息目錄審校介面用語。主視窗和編輯器會在填入檔名、書名或數量前比對訊息，並依英文原文區分部分同譯的操作，例如「編輯作者對應規則」和「測試作者對應規則」。

## 安裝與使用

1. 使用本機測試包，或下載[已發布的 Traditional Chinese Supplement-zh_TW-release.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/Traditional.Chinese.Supplement-zh_TW-release.zip)，不必解壓縮。
2. 在 calibre「偏好設定 → 外掛 → 從檔案載入外掛」安裝。
3. 在「偏好設定 → 介面外觀」選擇正體中文並套用。關閉電子書編輯器，重新啟動 calibre 後即自動生效。若原本已用正體中文，只要重新啟動即可。

支援 `zh_TW`、`zh_Hant`、`zh_Hant_TW`。停用或移除外掛後重新啟動，即恢復原介面。

![Traditional Chinese Supplement 操作畫面](./docs/images/interface.png)

正體中文補強啟用後的「偏好設定 → 快捷鍵」畫面。展開群組可查看動作名稱與按鍵。

## 範例：確認字型精簡結果

1. 選取含內嵌字型的 EPUB 測試副本，開啟「修整書籍」（部分入口仍顯示「修整書本」）。若工具列沒有此動作，可在「偏好設定 → 快捷鍵」搜尋「修整」並指定快捷鍵。
2. 勾選「精簡所有內嵌字型」和「顯示報告」。按選項旁的「關於」可查看說明。建議完成文字編輯後再精簡，以免日後新增的字元缺少對應字形。

![修整書籍視窗列出精簡所有內嵌字型及相關說明](./docs/images/polish.png)

圖中顯示精簡字型的說明。左側可分別選擇更新封面和加入書籍簡介頁。

3. 按「確定」執行修整。完成後查看每個字型的名稱及大小。按「查看完整記錄」可查閱原始工作記錄。

![修整報告分別顯示兩個字型的大小及合計比例](./docs/images/font-report.png)

範例中的兩個字型各剩原始大小的 99.8% 和 24.4%。合計剩下 41.7%，也就是節省了 58.3% 的容量。

## 限制與來源

- 外掛只修訂已收錄的介面文字。未收錄的訊息、閱讀器、轉換記錄及其他版本的不同措辭仍可能使用原譯或英文。上游變更介面或原文時，對照可能失效。
- 本外掛不會自行修改書籍、輸入內容、快捷鍵綁定或 calibre 語言檔。手動執行「修整書籍」時，calibre 會依勾選的項目修改書檔。
- 程式由[本倉庫](https://github.com/SamLaio/calibreMetadatImplode/tree/main/Traditional%20Chinese%20Supplement)維護。對照文字取自 calibre 9.18 至 9.20 及相關外掛。新版以 Windows、calibre 9.20 驗證，版本紀錄見 [CHANGELOG](./CHANGELOG.md)。
