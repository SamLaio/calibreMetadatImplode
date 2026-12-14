# DeDRM 10.0.9.1

**DeDRM** 會在 calibre 匯入或轉換前，嘗試處理支援的電子書保護格式。請只處理自己有權處理的內容。它不負責向書店下載書籍，也不會在安裝後掃描整個書庫。

手上只有 `.acsm` 時，請先使用 [DeACSM](https://github.com/SamLaio/calibreMetadatImplode/tree/main/DeACSM) 取得 EPUB 或 PDF。已經有書檔時，依取得書籍的程式或裝置選擇下方設定。

## 安裝與開啟設定

1. 下載本庫的 [DeDRM_plugin.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/DeDRM_plugin.zip)。此 ZIP 可直接安裝。上游整套工具的壓縮檔則需先找出內層的外掛 ZIP。
2. 在 calibre 選「偏好設定 → 外掛 → 從檔案載入外掛」，選取 ZIP，確認後重新啟動。使用 Plugin Hub 時也可選「從檔案安裝」。
3. 回到「偏好設定 → 外掛」，搜尋 `DeDRM`，選取後按「設定外掛」。正體中文跟隨 calibre 的介面語言，右上角「外掛說明」及部分診斷訊息仍為英文。

![DeDRM 操作畫面](./docs/images/interface.png)

DeDRM 設定頁。先按書籍來源選擇類別，下方兩個核取方塊是額外的 EPUB 處理選項。

## 依書籍來源設定

只需設定自己使用的來源。管理視窗內按「＋」新增，已有相容備份時可使用「匯入現有金鑰檔」。各類別可用按鈕不同。設定完成後關閉管理視窗，回到主設定頁按「確定」並套用。

| 書籍來源 | 選擇的按鈕與操作 |
| --- | --- |
| DeACSM 或 Adobe Digital Editions（ADE）取得的 EPUB／PDF | 先試匯入一本書。本版會嘗試讀取本機 DeACSM 授權。若需使用自己備份的 `.der`，按「Adobe Digital Editions 電子書 → 匯入現有金鑰檔」，選取對應帳號的檔案並核對清單。 |
| Kindle 電子紙裝置 | 選「Kindle 電子紙閱讀器」，按「＋」新增自己的裝置序號。應對應原本接收該書的裝置。 |
| 電腦或 Android 上的 Kindle 應用程式 | 依實際來源選「Mac／PC 版 Kindle 電子書」或「Android 版 Kindle 電子書」。在該類別管理相符的金鑰備份。電子紙裝置序號不適用於應用程式。 |
| 開啟時要求輸入密碼的 PDF | 選「Adobe PDF 密碼」，只在願意於本機保存密碼時加入自己已知的文件密碼。使用 ADE 授權的 PDF 請選第一列。 |
| 其他來源 | 依實際格式選 ADE PassHash、Mobipocket 或 eReader。雖然有「Readium LCP 電子書」按鈕，這個上游版本已停用 LCP 處理。 |

DeACSM 的「匯出帳號啟用資料」會產生供它自己還原的 ZIP。DeDRM 的 Adobe Digital Editions 匯入欄位接受的是「匯出帳號加密金鑰」產生的 DER。兩者用途不同。請勿公開設定檔、金鑰、裝置序號或含有這些資料的紀錄。

## 主畫面下方的兩個選項

- **還原 EPUB 混淆字型**預設開啟，會嘗試處理 EPUB 內的混淆字型。若輸出字型異常，保留原檔，關閉此選項後用副本比較。
- **移除浮水印**預設關閉。它會額外修改書籍內容，日常匯入可維持關閉。

## 如何使用與核對結果

1. 保留書庫外的原檔，先選一本有權處理的書。在 calibre 主視窗按「加入書籍」，選取實際書檔。外掛會自動執行，無須另找工具列按鈕。
2. 等匯入完成，再用檢視器開啟並核對內文、圖片與字型。書庫出現書名只代表已建檔，無法據此判斷處理是否成功。
3. 修改設定後，既有書目不會自動重跑。可在測試書庫重新加入原始副本驗證，確認結果前保留舊書與閱讀紀錄。

若仍無法閱讀，先核對原授權程式能否開啟該書、來源與設定類別是否相符，以及外掛有沒有停用。相同副檔名可能採用不同保護方式，新版 Kindle 格式等也可能不受支援。

## 來源

作者為 Apprentice Alf、Apprentice Harper、NoDRM、The Dark Reverser 和 i♥cabbages。採 GPL v3，見 LICENSE。
以 [noDRM/DeDRM_tools](https://github.com/noDRM/DeDRM_tools/tree/3373d938749117989dfd0a42cc947bf338d3ffda) 的 10.0.9 測試版為基準，取自本機 DeDRM_alpha_3373d938749117989dfd0a42cc947bf338d3ffda.zip，僅收錄 DeDRM。原始內層 DeDRM_plugin.zip 的 SHA-256 為 `6dd15ecb3cde6ba4ecc9653ca4dc43cf1ba6e674c684059aaf5f0c6b00a6c466`。
