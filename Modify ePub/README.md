# Modify ePub

版本：**1.8.15.1 正體中文修訂版**；最低 calibre：**3.48.0**；授權：GPL v3。
作者：Grant Drake，另有 Robert L. Hood、Leigh Parry 與 Charles Haley 的貢獻。

## 用途與操作

直接清理、修補 EPUB 的內容、樣式、封面與中繼資料，避免為小幅修改而重新轉檔。

1. 如果主工具列沒有 Modify ePub，先在「偏好設定 → 工具列與選單」加入按鈕。
2. 在「偏好設定 → 外掛」開啟 Modify ePub 的設定，先保留儲存前確認。回到書庫選一本測試用的 EPUB，開啟 Modify ePub。第一次只勾選要修正的項目，例如更新封面，避免同時清理樣式而無法判斷差異。
3. 檢查記錄後確認回寫；若停用儲存確認，外掛會直接回寫。操作前請先備份。

### 更新書籍簡介頁

1. 選取測試用的 EPUB，開啟 Modify ePub，按「全部清除」後勾選「新增/替換後設資料扉頁」。
2. 新增的簡介頁預設放在書首。若第一頁是可辨識的封面，簡介頁會放在封面後方。想新增在最後一頁時，另勾選「將扉頁置於書末」。
3. 按「確定」，確認回寫後開啟書籍，核對簡介頁的位置與內容。替換已有的新版 calibre 簡介頁時會保留原位置，即使勾選「將扉頁置於書末」也不會移動。

![Modify ePub 已勾選新增或替換後設資料扉頁](./docs/images/interface.png)

圖中只勾選「新增/替換後設資料扉頁」。若要重複使用同一組選項，可按「儲存」，下次再按「恢復」。

## 安裝與打包

下載 [Modify ePub-zh_TW-release.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/Modify.ePub-zh_TW-release.zip)，或在根目錄執行 `python -B build_release.py`。於 calibre「偏好設定 → 外掛 → 從檔案載入外掛」安裝後重新啟動。

## 更新與本地修改

- 採用上游 1.8.15 的簡介頁位置修正，新增拉脫維亞文，更新日文與波蘭文。正體中文提示會說明新增與替換的差別。
- 保留上游 1.8.14 的封面移除、替換及 calibre 9.18 標題與語言修正。檢查封面文字時保留原有樣式及標題。
- 補齊上游漏改的「移除封面」建構參數，避免執行時失敗。
- 保留上游 1.8.11 的非數值 CSS 邊距修正，以及本倉庫中文描述、說明、邊距回歸測試。
- 保留 `zh_TW`、`zh_Hant`、`zh_Hant_TW`，涵蓋 127 個介面字串。

## 來源

[上游 1.8.15 發行頁](https://github.com/kiwidude68/calibre_plugins/releases/tag/modify_epub-1.8.15)，[固定提交 `9bb4e541aeb5dd97cebe9a69dc90eccc747e960d`](https://github.com/kiwidude68/calibre_plugins/tree/9bb4e541aeb5dd97cebe9a69dc90eccc747e960d/modify_epub)。
完整更新紀錄見 [CHANGELOG](src/CHANGELOG.md)。

## 驗證與限制

```powershell
calibre-debug -e "Modify ePub/tests/test_margins.py"
calibre-debug -e "Modify ePub/tests/test_covers.py"
```

測試涵蓋 CSS 邊距、封面移除、標題與語言、簡介頁新增及替換。EPUB 2 依指南辨識封面，EPUB 3 另支援 calibre 標題頁屬性及導覽文件的封面地標。
