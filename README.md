# calibreMetadatImplode

本次發行提供 **33 支 calibre 外掛**，每支都有獨立的 ZIP 安裝包。點選下表的外掛名稱可查看安裝方式、操作步驟與使用限制。

歷次升級、整合發行及詳細驗證紀錄見 [CHANGELOG](./CHANGELOG.md)。

## 本專案來源、版號與修改點

| 項目 | 說明 |
| --- | --- |
| 專案來源 | [SamLaio/calibreMetadatImplode](https://github.com/SamLaio/calibreMetadatImplode) 整合上游程式、正體中文資源與本地修正。各外掛目錄保留原作者與授權資訊。 |
| 整合發行版號 | [GitHub v1.4.4](https://github.com/SamLaio/calibreMetadatImplode/releases/tag/v1.4.4)。個別外掛版號見下表。 |
| 專案層修改 | 各外掛原始碼置於各自的 `src/`。統一打包時排除隱藏檔、快取、`.po` 與自研外掛的 `messages.pot`，並將翻譯編譯為 `.mo`。 |

## 下載與安裝

1. 從 [GitHub 發行頁](https://github.com/SamLaio/calibreMetadatImplode/releases/latest) 下載所需外掛的 ZIP 安裝包，保留壓縮格式。
2. 在 calibre 選擇「偏好設定 → 外掛 → 從檔案載入外掛」，選取下載的 ZIP，依提示完成安裝並重新啟動 calibre。

**DeACSM 升級提醒**　新版顯示名稱為 ACSM Input，安裝包仍為 `DeACSM.zip`。建議先匯出帳號啟用資料。使用 Plugin Hub 0.4.9 以上或 GitHub Plugin Updater 0.3.7 以上可勾選 DeACSM 更新，自動複製預設設定與帳號目錄。手動安裝時請先移除舊版並重啟 calibre。詳見[升級與設定步驟](./DeACSM/README.md)。

## 各外掛簡介、來源與版號

下表列出本次發行的 33 支外掛。**DeACSM 已改名為 ACSM Input**，清單只列新名稱，安裝包沿用 `DeACSM.zip`。DeDRM 是另一支外掛，本次未收錄。

### 自研及獨立重寫外掛

| 外掛及完整說明 | 簡介 | 開發與功能參考來源 | 本倉庫版號 |
| --- | --- | --- | --- |
| [CBZ Output](./CBZ%20Output/README.md) | 依閱讀順序擷取書中圖片，保留封面並封裝為檔名不碰撞的 CBZ。 | 本倉庫獨立重寫，SamLiao & Codex；功能構想參考 [huyumars/calibre-cbz-convertor](https://github.com/huyumars/calibre-cbz-convertor)，見[設計記事](./CBZ%20Output/NOTES.md)。 | **0.1.1** |
| [Custom Column Layout](./Custom%20Column%20Layout/README.md) | 單本及批次編輯共用書庫的自訂欄位順序，可逐欄選擇是否將欄名放在輸入列上方。 | 本倉庫自行開發，SamLiao & Codex。 | **0.1** |
| [Embed Metadata Safe](./Embed%20Metadata%20Safe/README.md) | 清理 EPUB 的特定損壞自訂欄位資料，再嵌入書庫中繼資料。 | [本倉庫自有外掛](./Embed%20Metadata%20Safe/)，作者為 SamLiao 及 codex；沒有獨立上游。 | **1.0.2** |
| [Enhanced Search and Replace](./Enhanced%20Search%20and%20Replace/README.md) | Edit Book 全書文字類型勾選搜尋、定位與取代。 | 本倉庫自行開發；SamLiao & Codex，API 查核 Calibre v9.0.0／v9.17.0。 | **1.2.1** |
| [Export Folder](./exportFolder/README.md) | 從書庫右鍵選單直接匯出到預設資料夾。 | 本倉庫自行開發，SamLiao & Codex。 | **1.2.3** |
| [GitHub Plugin Updater](./GitHub%20Plugin%20Updater/README.md) | 從指定的 GitHub 倉庫檢查已安裝的 calibre 外掛是否有新版。可勾選多支外掛一起更新，並選擇是否保留舊版備份。 | 本倉庫自行開發，SamLiao & Codex。 | **0.3.7** |
| [Plugin Backup](./Plugin%20Backup/README.md) | 勾選或一次全部匯出／批次匯入第三方外掛與啟用狀態，可選是否包含設定；入口位於外掛偏好設定底部。 | 本倉庫自行開發，SamLiao & Codex。 | **0.1.1** |
| [Plugin Hub](./Plugin%20Hub/README.md) | 從 calibre 官方索引、GitHub 搜尋並安裝新外掛，也可從本機 ZIP 安裝。按兩下已安裝外掛的名稱即可開啟設定，也可指定更新來源、批次更新或移除外掛。 | 本倉庫自行開發，SamLiao & Codex；思路參考 Obtainium。 | **0.4.10** |
| [Skip ASCII Text Plugin](./Skip%20ASCII%20Text%20Plugin/README.md) | 保留檔名中的中文等原文字元，略過 ASCII 轉寫。 | 本倉庫獨立重寫，SamLiao & Codex；功能參考 [shiratori3/calibre-plugins v1.0.0](https://gitee.com/shiratori3/calibre-plugins/releases/tag/v1.0.0)，程式作者欄 Billy Zhou，原版採 BSD 3-Clause。 | **1.0.2** |
| [Tag Cloud](./Tag%20Cloud/README.md) | 側欄／浮動書目詞雲，支援欄位勾選、點選篩書、已選詞置前與自訂配色。 | 本倉庫自行開發，SamLiao & Codex；無獨立上游。 | **0.1.8** |
| [Toolbar Manager](./Toolbar%20Manager/README.md) | 單擊展開自訂外掛選單，右鍵管理工具列按鈕與外掛。 | 本倉庫自行開發；SamLiao & Codex。 | **1.1.0** |
| [Traditional Chinese Supplement](./Traditional%20Chinese%20Supplement/README.md) | 以臺灣慣用的正體中文補譯與修訂 calibre 介面、修整報告及部分第三方外掛文字。 | 本倉庫自行開發；SamLiao & Codex。 | **1.3.2** |
| [Virtual Library Builder](./Virtual%20Library%20Builder/README.md) | 建立、修改及刪除原生虛擬書庫，支援進階條件、整庫預覽與批次建立。 | 本倉庫自行開發，SamLiao & Codex；無獨立上游。 | **0.1.19** |
### 上游修訂外掛

#### 版號慣例

上游修訂版採「完整上游版號.x」，`x` 為本地修訂次數，從 `.1` 遞增；更新上游基準後重新從 `.1` 起算。例如 `1.5.0.1.0` 的第二次修訂為 `1.5.0.1.0.2`。自研及獨立重寫外掛、整合發行版各自管理版號。

| 外掛及完整說明 | 簡介 | 上游來源與比對基準 | 本倉庫版號 |
| --- | --- | --- | --- |
| [ACSM Input](./DeACSM/README.md) | 原名 DeACSM，匯入 ACSM 並取得 EPUB 或 PDF。 | [Leseratte10](https://github.com/Leseratte10/acsm-calibre-plugin/releases/tag/v0.1.1)，基準 **0.1.1**。 | **0.1.1.1** |
| [Anobii Fetcher](./Anobii%20Fetcher/README.md) | 從 Anobii 取得書目及封面。 | Civa Lin（林雪凡）；[MobileRead](https://www.mobileread.com/forums/showthread.php?t=220081)，MIT，基準 **1.1.0**；SamLiao & Codex 改寫。 | **1.1.0.2** |
| [AZW6 Image Merge](./AZW6%20Image%20Merge/README.md) | 將 Amazon AZW6 sidecar 高畫質圖片合併至主書檔。 | Andrew Timson；[HamsterExAstris/calibre-azw6-image-merge，提交 `63f76d4`](https://github.com/HamsterExAstris/calibre-azw6-image-merge/tree/63f76d46e19de901536b9bc7c1a02998f26c439b)，基準 **1.0.0**。 | **1.0.0.1** |
| [Columns Helper](./Columns%20Helper/README.md) | 預覽、建立及管理自訂欄位與套組，提供範本測試、篩選及排序。 | Comfy.n；[MobileRead 官方討論串](https://www.mobileread.com/forums/showthread.php?t=372614)，基準 **2.1.1** 安裝包。 | **2.1.1.1** |
| [Count Pages](./Count%20Pages/README.md) | 計算或下載頁數、字數與可讀性統計，寫入自訂欄位。 | Grant Drake；[kiwidude68/calibre_plugins/count_pages，提交 `d46d919`](https://github.com/kiwidude68/calibre_plugins/tree/d46d9197ac2f78e98f2a774a6afbf8d54d9ce68a/count_pages)，基準 **1.15.3**。 | **1.15.3.1** |
| [CrossPoint Reader](./CrossPoint%20Reader/README.md) | 將 CrossPoint 閱讀器作為無線裝置，傳送與讀取 EPUB、XTC 與 XTCH 書單，先驗證服務再切換裝置介面。 | CrossPoint Reader；[官方 v0.2.10](https://github.com/crosspoint-reader/calibre-plugins/tree/6eefd7a838e85281d1c92729f508e84d09e1a615)，MIT；基準 **0.2.10**。 | **0.2.10.1** |
| [Diaps Editing Toolbag](./Diaps%20Editing%20Toolbag/README.md) | 在編輯書本中批次編輯 HTML 標籤、轉換西文智慧標點及 CSS cm／em 單位。 | DiapDealer（Doug Massay）；[dougmassay/toolbag-calibre-plugin，提交 `4589e1a`](https://github.com/dougmassay/toolbag-calibre-plugin/tree/4589e1ad30421d1a7698fc26464cb20336a61771)，基準 **0.5.0**。 | **0.5.0.1** |
| [EpubSplit](./EpubSplit/README.md) | 按目錄或章節將 EPUB 拆成多本新書。 | Jim Miller；[JimmXinu/EpubSplit，標籤 `v3.12.0`](https://github.com/JimmXinu/EpubSplit/tree/a0b31ea9c0c9b439329574c4752b24eaaab67f72)，基準 **3.12.0**。 | **3.12.0.2** |
| [Extract ISBN](./Extract%20ISBN/README.md) | 從電子書內文擷取 ISBN，確認後更新書庫識別碼。 | Grant Drake；[kiwidude68/calibre_plugins/extract_isbn，提交 `2a2dbb2`](https://github.com/kiwidude68/calibre_plugins/tree/2a2dbb2469ec6e68179cd71ba943db240045d097/extract_isbn)，程式宣告 **1.6.7**。 | **1.6.7.1** |
| [Find Duplicates](./Find%20Duplicates/README.md) | 依書目規則找重複書籍，也支援格式檔案的二進位比對。 | Grant Drake；[kiwidude68/calibre_plugins/find_duplicates，提交 `91b0f23`](https://github.com/kiwidude68/calibre_plugins/tree/91b0f23da54fa8f020ba387e1f13a1321706c0ff/find_duplicates)，基準 **1.10.11**；早期來源為 JimmXinu 分支。 | **1.10.11.1** |
| [Generate Cover](./Generate%20Cover/README.md) | 用圖片與書目資料製作自訂封面。 | Grant Drake；[kiwidude68/calibre_plugins/generate_cover](https://github.com/kiwidude68/calibre_plugins/tree/cd41919f50ce650c45f652f05bbb4327f243a171/generate_cover)，基準 2.5.4。 | **2.5.4.2** |
| [Goodreads](./Goodreads/README.md) | 從 Goodreads 下載書籍中繼資料與封面。 | Grant Drake；[上游](https://github.com/kiwidude68/calibre_plugins/tree/eebb28bb23bce7d57606ff2084ff1d5edd2bf37a/goodreads)，基準 **1.10.1**。 | **1.10.1.1** |
| [Goodreads Sync](./Goodreads%20Sync/README.md) | 同步 Goodreads 書架、評分、書評與閱讀進度。 | Grant Drake；[上游](https://github.com/kiwidude68/calibre_plugins/tree/a6275430d4908f4538b5bb61ac670ca5a9ed6a2d/goodreads_sync)，基準 **1.17.8**。 | **1.17.8.1** |
| [Hardcover Sync](./HardCover%20Sync/README.md) | 同步 Hardcover 清單與閱讀資料，擷取書籍 ISBN。 | Juan York；[jojuyo/calibre-hardcover-sync-plugin](https://github.com/jojuyo/calibre-hardcover-sync-plugin)，上游 GitHub 發行基準 **0.4.0**。 | **0.4.0.5** |
| [Manage Series](./Manage%20Series/README.md) | 集中調整系列名稱、順序、整數及小數編號，支援鎖定與自訂系列欄位。 | Grant Drake；[kiwidude68/calibre_plugins/manage_series，提交 `c01cf614`](https://github.com/kiwidude68/calibre_plugins/tree/c01cf614f0c6da3c996d7010a0fbba4a68623f66/manage_series)，基準 **1.5.5**。 | **1.5.5.1** |
| [Markdown Output](./Markdown%20Output/README.md) | 將書籍轉為 Markdown，保留連結與圖片參照。 | The_book；[原始討論串](https://www.mobileread.com/forums/showthread.php?t=328999)，本機安裝包基準 **1.0.3**。 | **1.0.3.1** |
| [Modify ePub](./Modify%20ePub/README.md) | 直接清理與修改 EPUB，免經轉檔流程。 | Grant Drake 等；[kiwidude68/calibre_plugins/modify_epub，提交 `9bb4e54`](https://github.com/kiwidude68/calibre_plugins/tree/9bb4e541aeb5dd97cebe9a69dc90eccc747e960d/modify_epub)，基準 **1.8.15**。 | **1.8.15.1** |
| [Send to Kindle](./Send%20to%20Kindle/README.md) | 透過 calibre 電子郵件設定寄書到 Kindle，可指定寄送書名與檔名。 | BookFere／bookfere.com；[bookfere/Send-to-Kindle-Calibre-Plugin，標籤 `v1.1.1`](https://github.com/bookfere/Send-to-Kindle-Calibre-Plugin/tree/e57861e85fcddded1344d784e3c1d4cc4306520c)，基準 **1.1.1**。 | **1.1.1.1** |
| [Shortcuts Helper](./Shortcuts%20Helper/README.md) | 快速開啟快捷鍵設定與目前清單，提供搜尋、排序與自訂按鍵標示。 | Comfy.n；[官方 1.1 附件](https://www.mobileread.com/forums/showthread.php?t=372349)，程式數字基準 **1.1.0**；GPL v3。 | **1.1.0.1** |
| [ZIP-RAR to Comic Book](./ZIP-RAR%20to%20Comic%20Book/README.md) | 為當前書籍的 ZIP／RAR 補上 CBZ／CBR。 | Saume；[MobileRead 原帖](https://www.mobileread.com/forums/showthread.php?t=309478)，GPL v3，基準 **1.0.0**。 | **1.0.0.2** |

## 各外掛修改摘要

### 自研及獨立重寫外掛

| 外掛 | 修改摘要 |
| --- | --- |
| CBZ Output | 依閱讀順序封裝圖片，處理同名檔案並保留封面。 |
| Custom Column Layout | 可拖曳排序、逐欄勾選折行。從單本編輯的「自訂中繼資料」分頁開啟「欄位排版」，按「套用並重載」即可看到新排版，並保留未儲存的內容。 |
| Embed Metadata Safe | 嵌入前清理缺少 datatype 的自訂欄位資料，提供進度、取消及錯誤摘要。 |
| Enhanced Search and Replace | 支援全書文字與 HTML 原始碼搜尋、正規表示式群組、即時預覽及批次取代復原。 |
| Export Folder | 提供範本編輯器，依格式優先順序逐本匯出第一個可用格式。 |
| GitHub Plugin Updater | 支援改名升級、自動遷移設定、備份專屬資料夾與失敗回復。可與 Plugin Hub 並存，設定各自儲存。 |
| Plugin Backup | 可備份指定外掛設定或完整設定及工具列配置，還原時保留本機書庫位置。 |
| Plugin Hub | 支援改名升級、自動遷移設定、備份專屬資料夾與失敗回復。主清單按兩下名稱開啟設定，按住 Ctrl 再按兩下可複製名稱。 |
| Skip ASCII Text Plugin | 保留 Unicode，支援即時切換並避免覆蓋其他外掛替換的函式。 |
| Tag Cloud | 提供側欄與浮動視窗、獨立快捷鍵、交集篩選及詞雲配色。 |
| Toolbar Manager | 單擊展開自訂選單，雙欄編輯可排序及加入分隔線。保留主功能、多層子選單與右鍵管理。 |
| Traditional Chinese Supplement | 補譯 calibre 9.21.0 的內建外掛、AI、互動故事、Kobo、轉換規則、微調及修整報告。加入閱讀器動作對照、裝置進度，以及範本、書庫、伺服器、文法檢查與朗讀提示，保留欄名、指令及運算結果。 |
| Virtual Library Builder | 可直接編輯搜尋式，套用搜尋與建立書庫均依編輯內容執行，支援條件群組。 |

### 上游修訂外掛

| 外掛 | 修改摘要 |
| --- | --- |
| ACSM Input | 支援 ByteBooks，保留正體中文設定與借閱管理，升級前先備份授權並移除 DeACSM。 |
| Anobii Fetcher | 改用 Python 3、背景瀏覽器與公開書頁的 JSON-LD，保留 anobii_id，提供正體中文說明及錯誤訊息。 |
| AZW6 Image Merge | 改用 calibre 內建 Pillow 辨識圖片格式，保留 JPEG 備援及 TIFF、WDP 對應。 |
| Columns Helper | 提供原生正體中文介面，支援欄位預覽、篩選與範本測試。 |
| Count Pages | 整合上游 Goodreads 網址修正，補齊正體中文提示並保護英文斷句模型。 |
| CrossPoint Reader | 支援 XTC 與 XTCH，修正退出後重連及 EPUB 拆分錨點，保留裝置驗證、冷卻與閱讀位置對照。 |
| Diaps Editing Toolbag | 補齊正體中文介面與說明，修正 Qt 6 相容性、批次錯誤處理與快捷鍵衝突。 |
| EpubSplit | 保留完整上游版號，修正多段版號造成的初始化與圖示問題。 |
| Extract ISBN | 修正 ISBN-10 小寫 x 校驗、PDF 書尾掃描方向與缺少格式的提示。 |
| Find Duplicates | 整合正體中文介面、語系別名與中文說明，沿用上游比對核心。 |
| Generate Cover | 支援自動縮字、背景切換、批次取消及設定匯入，修正旋轉文字處理。 |
| Goodreads | 保留書名、作者及識別碼比對，新增受限回應辨識與逐次延長的重試間隔。 |
| Goodreads Sync | 區分頁碼與已讀百分比，修正零進度及備註傳送，複製書架評分時保留半星，新增書架選項的正體中文翻譯。 |
| Hardcover Sync | 保留預設及自訂欄名、查詢名稱、書單內容與原有同步格式，介面語言不再觸發欄位改名。 |
| Manage Series | 修正 Qt 6 相容性、自訂系列欄位選取與小數累加精度。 |
| Markdown Output | 提供獨立中文設定頁，修正新版 calibre 相容性。 |
| Modify ePub | 替換書籍簡介頁時保留原位置，新增時辨識書首封面，保留封面與 CSS 邊距修正。 |
| Send to Kindle | 依書庫範本產生寄送檔名，保留 Unicode 字元並修正偏好格式設定。 |
| Shortcuts Helper | 補齊正體中文，修正 Qt 6 色彩、排序、自訂標記與表頭重複連接。 |
| ZIP-RAR to Comic Book | 改為只處理當前書籍，保留原格式與既有漫畫格式，提供正體中文說明。 |

## calibre 9.21.0 相容性

| 外掛 | 驗證範圍 |
| --- | --- |
| Custom Column Layout | 依書庫排序、單本及批次編輯、逐欄折行、單本重載時保留未儲存內容、還原與停用 |
| Hardcover Sync | 首次設定、既有欄位名稱與同步資料保留 |
| Plugin Hub | 主清單排序後開啟外掛設定、儲存與取消、複製名稱及保留勾選狀態 |
| Traditional Chinese Supplement | 主視窗、內建閱讀器、AI 與 Kobo 設定、微調及規則原值、修整報告與背景工作環境隔離 |

## calibre 9.19 相容性

Custom Column Layout 需要 calibre 9.21.0 以上。本次發行的其餘 32 支外掛所宣告的最低版本均不高於 9.19。若使用較舊的 calibre，請先查看 [plugins.json](./plugins.json) 中各外掛的 `minimum_calibre_version`。

下表列出各外掛在 calibre 9.19 的既有驗證範圍。受測版號與詳細結果見 [相容性與核對紀錄](./CHANGELOG.md#calibre-919-相容性與核對紀錄)。

| 外掛 | 驗證範圍 |
| --- | --- |
| CBZ Output | 封面、同名圖片、閱讀順序與純文字來源錯誤處理 |
| Columns Helper | 欄位預覽、篩選、範本測試、儲存及資料庫重開 |
| CrossPoint Reader | 裝置探索、連線、語言設定與閱讀位置對照，尚未以實體閱讀器驗收 |
| Diaps Editing Toolbag | 編輯器三項工具、取消、錯誤回復及檔案儲存重開 |
| Embed Metadata Safe | EPUB 中繼資料嵌入 |
| Enhanced Search and Replace | 搜尋、取代、格式驗證、復原及編輯器儲存重開 |
| EpubSplit | 安裝包初始化、圖示與多段版號顯示 |
| Export Folder | EPUB 與 PDF 匯出、格式優先順序及範本編輯 |
| GitHub Plugin Updater | GitHub 清單、勾選更新與備份 |
| Hardcover Sync | 首次設定欄位時提前關閉或正常確認 |
| Manage Series | 系列編號、自訂欄位、取消、資料寫回與重開 |
| Plugin Backup | 偏好設定入口、匯入匯出、停用狀態、覆蓋與失敗回復 |
| Plugin Hub | 來源綁定、校驗值、存取權杖、限流、備份與失敗回復 |
| Shortcuts Helper | 中文工具列、快捷鍵清單、設定頁與排序 |
| Skip ASCII Text Plugin | Unicode 處理、切換及函式還原 |
| Tag Cloud | 側欄與浮窗切換、快捷鍵、標籤篩選、作者切換與書目寫回 |
| Toolbar Manager | 工具列配置與失敗回復。此範圍未涵蓋 1.1.0 的自訂選單 |
| Traditional Chinese Supplement | 主視窗選單與介面文字顯示 |
| Virtual Library Builder | 快速尋找、快捷鍵、單一視窗、條件篩選及翻譯欄位 |

實際裝置傳輸及所有第三方外掛組合尚未完整驗證。

## 檢查外掛更新

在 Plugin Hub 或 GitHub Plugin Updater 的「管理來源」加入本倉庫的 [GitHub 網址](https://github.com/SamLaio/calibreMetadatImplode)，儲存後按「檢查更新」。更新器會讀取[最新正式發行的清單](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/plugins.json)，依個別外掛的版號與內容摘要比對。僅更新包內說明時，版號會維持不變，更新器可能提示同版內容不同。

[根目錄清單](./plugins.json) 列出外掛識別碼、版號、檔名、大小及 SHA-256。建立自訂更新來源時，請參閱[清單格式](./GitHub%20Plugin%20Updater/MANIFEST.md)與[來源設定指南](./GitHub%20Plugin%20Updater/SOURCE_GUIDE.md)。
