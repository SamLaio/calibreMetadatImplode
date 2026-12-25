# CrossPoint Reader

本倉庫版本：**0.2.10.1**；上游基準：**0.2.10**；作者：**CrossPoint Reader**；本地修訂：SamLiao & Codex；授權：**MIT**；最低 calibre：**9.19.0**。

## 用途與操作

將 CrossPoint 韌體的閱讀器作為 calibre 無線裝置，讀取 EPUB、XTC 和 XTCH 書單，傳送及刪除書籍。

1. 下載 [CrossPoint Reader-zh_TW-release.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/CrossPoint.Reader-zh_TW-release.zip)，在「偏好設定 → 外掛 → 從檔案載入外掛」選取 ZIP，重新啟動 calibre。同名外掛會取代舊版；若先前停用，請先在外掛偏好設定啟用。
2. 讓電腦與閱讀器位於同一可互通的網路，在閱讀器開啟檔案傳輸／calibre 無線模式。
3. 在「偏好設定 → 外掛」選取 CrossPoint Reader，按「設定外掛」調整主機、WebSocket 連接埠與上傳路徑；預設為 `192.168.4.1`、`81`、`/`。HTTP 檔案服務使用閱讀器的連接埠 80。按「確定」儲存並套用。
4. 連線後選取一本書，按「傳送到裝置」，待工作完成後在裝置書單確認檔名。EPUB 最佳化預設關閉，啟用後也不會改寫 XTC 或 XTCH。
5. 在 calibre 退出裝置後，請先關閉閱讀器的無線傳輸模式。外掛會等候十秒，連續兩次搜尋不到閱讀器後才恢復自動連線。若手動停止外掛，須在 calibre 重新啟動外掛或重開程式。

首次傳送建議先保留預設的重試與逾時設定，選一本書測試。若要縮小圖片，才開啟「傳輸前最佳化 EPUB」，核對目標裝置與 JPEG 品質。彩色圖書若要保留色彩，請取消勾選「將圖片轉為灰階」。未確認前，請勿開啟覆蓋同名檔案。

![CrossPoint Reader 操作畫面](./docs/images/interface.png)

CrossPoint Reader 的裝置設定。主機與連接埠要配合閱讀器顯示的連線資訊。

## 本次上游更新

支援 XTC 與 XTCH。勾選「讀取自行放入的 EPUB 中繼資料」後，只會下載未能從快取或書庫配對的 EPUB。XTC、XTCH 仍可從快取或檔名配對。

最佳化 EPUB 時，若章節拆分後的各段共用同一個錨點，目錄會連到第一段。拆分前後的閱讀位置對照檔仍需韌體支援。

## 本地修正

- 舊 0.1.0 接受任何 UDP 回覆，未確認檔案服務便回報連接。新版辨識 CrossPoint 探索回覆及有效連接埠，並確認 `/api/files` 能回傳正確格式，才宣告裝置存在。
- 連線期間約每五秒檢查檔案服務；離線或讀取失敗時清除連線狀態並暫停重試十秒，避免持續誤切裝置介面。
- 書單讀取失敗會明確報錯，不當作空書庫；採用上游目前的 calibre 原生 BookList，避免舊版清單型別不符。
- 退出裝置後暫停重連，手動停止外掛後停止探索，並確實關閉探索使用的通訊端。沿用上游設定鍵，保留主機與傳輸選項。

## 限制

UDP 探索需要區域網路廣播可達；VPN、訪客 Wi-Fi、AP 隔離、防火牆或未開啟閱讀器服務都可能阻擋連線。真實網路在驗證後仍可能中斷，無法保證傳輸期間永遠連線。設定、傳輸進度、摘要、錯誤及文字最佳化提示已加入 134 條原生正體中文翻譯；設定鍵、裝置型號、檔名、通訊指令及參數保持原樣。

書單與傳送流程須由閱讀器韌體支援對應的檔案格式。未使用實體 X3／X4 驗證。

## 來源

[crosspoint-reader/calibre-plugins v0.2.10](https://github.com/crosspoint-reader/calibre-plugins/tree/6eefd7a838e85281d1c92729f508e84d09e1a615)，固定提交 `6eefd7a838e85281d1c92729f508e84d09e1a615`。通訊格式對照[韌體端點文件](https://github.com/crosspoint-reader/crosspoint-reader/blob/master/docs/webserver-endpoints.md)。上游英文說明保留於安裝包內 `UPSTREAM_README.md`；變更見 [CHANGELOG](./CHANGELOG.md)。
