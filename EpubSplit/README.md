# EpubSplit

版本：**3.12.0.2（本倉庫修訂版）**；最低 calibre：**3.48.0**；作者：**Jim Miller**；授權：GPL v3。上游固定基準為官方 3.12.0。

`EpubSplit` 是把一本 EPUB 拆成多本新書的 calibre 外掛。
它特別適合處理合集、雜誌、連載或長篇作品，讓你可以把同一本 EPUB 依章節或 TOC 節點拆成獨立條目。

## 功能

- 依目錄或章節節點拆分 EPUB
- 產生新的獨立書籍與中繼資料
- 支援 EPUB2 的 NCX 目錄；本倉庫另加入 EPUB3 導覽目錄解析，並依來源版本輸出 EPUB2 或 EPUB3
- 保留必要資源與內部連結修正
- HTML 解析器依序嘗試 `html5lib`、`lxml` 與 `html.parser`

## 設定與使用

若書庫工具列找不到按鈕，請先在「偏好設定 → 工具列與選單」把 `EpubSplit` 加入主工具列。從「偏好設定 → 外掛」選取此外掛，按「設定外掛」可調整預設值。

1. 設定頁的基本選項可決定建立新書時是否開啟書目編輯，另可指定要帶入的自訂欄位。初次使用建議保留編輯書目的步驟。
2. 選取一本未受 DRM 保護的 EPUB，開啟 EpubSplit，依目錄核對章節範圍。要把連續幾章合成一冊，選取這幾節後建立一本新書。
3. 若要每節各自成書，選「每個章節一本書」。先確認章名，避免輸出多本同名書籍。
4. 填妥新書名稱與作者後，到書庫逐本開啟，核對章首、章尾、圖片及目錄。確認前請保留原書。

![EpubSplit 操作畫面](./docs/images/interface.png)

EpubSplit 的基本設定。可選擇建立新書時是否先編輯書目資料。

## 安裝

下載 [EpubSplit-zh_TW-release.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/EpubSplit-zh_TW-release.zip)，於 calibre「偏好設定 → 外掛 → 從檔案載入外掛」安裝並重新啟動。上游官方 ZIP 不含本倉庫的 EPUB3 修改。

## 原始 GitHub

- [JimmXinu/EpubSplit](https://github.com/JimmXinu/EpubSplit)

## 結構

- `src/`：外掛原始碼
- `src/translations/`：語系檔，包含正體中文

## 打包

在倉庫根目錄執行：

```powershell
python build_release.py
```

發布 zip 會輸出到 `dist/EpubSplit-zh_TW-release.zip`。

更新紀錄見 [CHANGELOG](./CHANGELOG.md)。

## 更新紀錄

- **3.12.0.2（2026-11-27）**：修正初始化僅接受三段版號而中斷的問題，完整顯示上游基準與本地修訂版號，恢復工具列圖示及按鈕連線；維護腳本支援任意段數，保留完整上游基準、只遞增最後本地修訂段，並修正 Windows 跨磁碟暫存檔取代問題。

倉庫中的 `src/version_update.py` 支援指定完整版號。`test` 與 `release` 都會遞增最後一段，因此同一批修訂只設定一次版號。重建時直接執行根目錄的 `build_release.py`，不要重複進版。
