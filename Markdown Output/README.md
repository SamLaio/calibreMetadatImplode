# Markdown Output

版本：**1.0.3.1**；原作者：**The_book**。基於上游 **1.0.3**，本倉庫負責正體中文與下列修訂；隨整合版 v1.3.17 發布。最低 calibre 5.0（Python 3），實測為 9.18.0。

## 用途

將電子書輸出為 Markdown，沿用 calibre TXTOutput 轉換核心，保留連結與圖片參照。

## 安裝與使用

1. 下載 [Markdown Output-zh_TW-release.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/Markdown.Output-zh_TW-release.zip)，不必解壓縮。
2. 在 calibre「偏好設定 → 外掛 → 從檔案載入外掛」安裝並重新啟動。
3. 選一本書，按「轉換書籍」，右上角輸出格式選 MD，再開啟左側的「Markdown 輸出」。
4. 一般中文文件可先用 UTF-8，將「每行最多字元」設為 0（不限制）。若指定行寬，且希望沒有空白的中文段落也按行寬切開，再勾選「沒有空白時也強制換行」。
5. 依需要加入目錄、保留連結及圖片參照。保留參照只表示文字中有圖片路徑，搬移 Markdown 時也要檢查圖片是否可用。按「確定」轉換，完成後從書籍格式開啟 MD 檢查換行與連結。

此外掛直接提供中文，不依賴「正體中文補強」外掛。

![Markdown Output 操作畫面](./docs/images/interface.png)

Markdown 輸出設定。換行、目錄、連結、圖片參照與編碼可分別調整。

## 本倉庫修改

- 以本機原版 1.0.3 匯入，保留 The_book 作者與原轉換核心。
- 改為獨立設定頁，移除對 calibre TXT 輸出頁 `gridLayout`、`label_4` 等舊元件的依賴，修正在 calibre 9.18.0 無法開啟設定頁的問題。
- 直接將七個設定選項及說明改為正體中文；換行格式與字元編碼保留原有技術值。
- 保留 `Markdown_output` 設定識別及七個內部選項鍵；驗證選項儲存與實際 EPUB → Markdown 轉檔的中文、連結和圖片參照。

## 來源

[原始專案／討論串](https://www.mobileread.com/forums/showthread.php?t=328999)。匯入日期：2026-11-09。

本機原安裝包 SHA-256：`ac62626195d285a743bb3e7af8f9a4250960f056eb04d48080e4a70f631ffdf8`。

## 測試與限制

Windows、calibre 9.18.0 已通過設定頁、版本與實際 EPUB 轉換測試。設定頁直接提供中文，沒有另附三種語系別名的翻譯目錄。

換行及編碼的技術值保留英文以維持參數相容。已測試一份含中文、連結與圖片的 EPUB；未逐一驗收所有來源格式與排版。原安裝包沒有附獨立授權檔，保留原作者及來源資訊。

```powershell
$env:CALIBRE_CONFIG_DIRECTORY = Join-Path $PWD 'dist/standalone-qa/config'
$env:QT_QPA_PLATFORM = 'offscreen'
calibre-debug -e "Markdown Output/tests/test_markdown_output.py"
python -B "Markdown Output/tests/test_conversion.py"
```
