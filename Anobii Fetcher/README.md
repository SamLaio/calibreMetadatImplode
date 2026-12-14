# Anobii Fetcher

本倉庫版 **1.1.0.2**，上游基準 **1.1.0**。原作者 Civa Lin（林雪凡），本地改寫 SamLiao & Codex。採 MIT 授權，原始聲明見套件內 COPYING。

來源為 [MobileRead 原始發表頁](https://www.mobileread.com/forums/showthread.php?t=220081) 與 [calibre 官方索引附件 220081.zip](https://code.calibre-ebook.com/plugins/220081.zip)。保留原外掛名稱及 anobii_id，改用 Python 3 和公開書頁的 JSON-LD 取得書目與封面。

外掛說明與查詢錯誤訊息支援正體中文。書目內容保留網站原文。

## 安裝與使用

1. 在 calibre 9.19.0 以上版本從檔案載入 [Anobii Fetcher.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/Anobii.Fetcher.zip)，重啟後在「偏好設定 → 下載詮釋資料」啟用 Anobii Fetcher。若原本有同名修改版，請先備份。

   在來源的設定頁勾選希望下載的欄位，例如出版日期、出版社或評論。若想保留書庫中的評論，請取消勾選該欄位。
2. 選書後使用「下載書目資料」。優先使用 anobii_id，其次為 ISBN，最後使用書名與作者。可取得書名、作者、出版社、出版日、ISBN、簡介與封面，依網站資料而定。
3. 使用 Plugin Hub 時，請選擇本倉庫的來源。官方索引的 1.1.0 仍使用 Python 2 模組。

查詢會將搜尋條件送至 Anobii。需要能執行 calibre-debug 與內建 Qt WebEngine，透過背景瀏覽器載入公開頁面，最多處理前三個相異書頁。網站反應慢、無結果或頁面格式變更時可能無法取得資料。無須輸入帳號或密碼。

![Anobii Fetcher 操作畫面](./docs/images/interface.png)

Anobii Fetcher 的下載欄位設定。取消勾選的欄位不會由這個來源提供。
