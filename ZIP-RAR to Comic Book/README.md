# ZIP-RAR to Comic Book

本倉庫版 **1.0.0.2**，上游基準 **1.0.0**。原作者 Saume（MobileRead 帳號 Saumee），修改與正體中文由 SamLiao & Codex 維護。採 GPL v3 授權，全文見 ZIP 內的 LICENSE。

來源為 [MobileRead 原始發表頁](https://www.mobileread.com/forums/showthread.php?t=309478) 的 [SaumeZipToCbz-1_0_0.zip](https://www.mobileread.com/forums/attachment.php?attachmentid=165246&d=1532740236)。上游附件 SHA-256 為 `279a718ebb482003e81732d1f9ad2df88bce6497a0294fddb753935aa31f6f7e`。

## 安裝與使用

在 calibre 9.19.0 以上的「偏好設定 → 外掛 → 從檔案載入外掛」選擇 [SaumeZipToCbz-1_0_0_2.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/download/v1.3.47/SaumeZipToCbz-1_0_0_2.zip)，重新啟動 calibre。同名舊版會被取代，建議先備份。

新增書籍、匯入格式或轉檔後，若 calibre 將該書的格式登錄為 ZIP 或 RAR，外掛會自動替該書補上 CBZ 或 CBR。保留原檔，不覆蓋既有漫畫格式，不掃描其他書籍。例如新增一本只含 ZIP 的漫畫後，選取該書，在詳細資料的格式欄確認 ZIP 和 CBZ 同時存在。若已登錄為 CBZ，無須再次處理。外掛沒有獨立操作視窗，可在偏好設定停用。

外掛直接複製壓縮檔內容，不解壓、不轉碼，也不判斷是否為漫畫。一般 ZIP／RAR 也可能多出漫畫格式並占用額外空間。若書庫含大量非漫畫壓縮檔，請留意這項限制。

![ZIP-RAR to Comic Book 操作畫面](./docs/images/interface.png)

在「偏好設定 → 外掛」選取 ZIP-RAR to Comic Book。這支外掛隨匯入事件執行，可在此啟用或停用。
