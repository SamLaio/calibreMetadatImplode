# GitHub 與 Gitea 更新清單規格（第 1 版）

每支外掛使用固定且唯一的 `id`，不要把版號或檔名當成識別碼。更新器分開追蹤兩站的來源，只在使用者指定的來源內比較外掛版號。

## 清單

以下以 GitHub 正式發行附件 `plugins.json` 為例。

```json
{
  "format": "calibre-github-plugins",
  "schema": 1,
  "source": "github:example/plugins",
  "plugins": [
    {
      "id": "example.my-plugin",
      "name": "My Plugin",
      "version": [0, 1],
      "minimum_calibre_version": [9, 19, 0],
      "supported_platforms": ["windows", "osx", "linux"],
      "asset": "My Plugin.zip",
      "size": 12345,
      "sha256": "替換為包內內容的 64 字元小寫十六進位 SHA-256",
      "package_sha256": "替換為完成的 ZIP 的 64 字元小寫十六進位 SHA-256"
    }
  ]
}
```

`name`、`version`、`minimum_calibre_version`、`supported_platforms` 須與 calibre 外掛類別的宣告相符。`asset` 是同批發行中唯一的 ZIP 附件名稱，`size` 是檔案的位元組數。若 GitHub 將檔名中的空白改為句點，更新器會先比對原名，再比對改名後的附件。下載位置由該站的發行附件決定，清單不接受任意下載網址。

## 兩站清單的差異

| 項目 | GitHub | Gitea |
| --- | --- | --- |
| 建置檔案 | `dist/plugins.json` | `dist/gitea/plugins.json` |
| 本倉庫的 `source` | `github:samlaio/calibremetadatimplode` | `gitea:https://git.samliao.idv.tw/sam/calibremetadatimplode` |
| `identity_source` | 省略，沿用 `source` | 與 GitHub 的 `source` 相同 |
| 整合標籤範例 | `v1.4.0` | `v1.4.0.1` |

兩站的 `plugins` 陣列完全相同，包含外掛版號、檔名、大小與兩種 SHA-256。整合版號只用於發行標籤，不寫進外掛的 `version`。Gitea 沿用 GitHub 套件身分，無須重打 ZIP。

## 包內身分檔

ZIP 根層 `github-plugin-identity.json`：

```json
{
  "id": "example.my-plugin",
  "source": "github:example/plugins",
  "sha256": "與清單 sha256 一致的 64 字元內容 SHA-256"
}
```

身分檔記 ID、來源與內容 `sha256`，不放自己的完整 ZIP SHA，以免自我引用。版號保存在清單與程式宣告，下載後互相核對。

## 製作順序

1. 核對上次正式發行的清單。程式或介面行為有變更時，每支外掛在兩次正式發行之間最多進版一次。只更新說明或重新打包時，沿用原版號。
2. 執行 `python -B build_release.py`。腳本排除快取和翻譯原始檔，固定檔案順序、時間戳與權限。先計算內容摘要，再寫入身分檔。
3. 關閉 ZIP 後計算檔案大小及完整檔案的 SHA-256，分別填入 `size` 與 `package_sha256`。核對 `sha256` 與包內身分檔一致。只改包內說明也會改變內容摘要，更新器可能顯示同版內容不同。
4. 依[兩站發行步驟](./SOURCE_GUIDE.md#三發布與加入來源)分別同步根目錄快照和附件。每站只上傳該站的 `plugins.json` 與清單列出的 ZIP。不得將 Gitea 清單上傳至 GitHub。

GitHub API 依[最新正式發行版](https://docs.github.com/en/rest/releases/releases#get-the-latest-release)取得附件。公開倉庫可匿名查詢，遇到頻率限制時請稍後再試。

## 內容 SHA 的確切算法

SHA-256 初始輸入為 UTF-8／ASCII 位元組 `calibre-plugin-content-v1` 加一個 NUL 位元組。按 ZIP 項目檔名的字串升序處理所有檔案，跳過目錄與根層 `github-plugin-identity.json`。每個檔案依序加入：UTF-8 檔名位元組長度（8 位元組無號大端序）、UTF-8 檔名、解壓後檔案大小（8 位元組無號大端序）、解壓後完整內容。最後輸出小寫十六進位摘要。長度欄位避免不同路徑／內容組合混淆。ZIP 時間、權限、壓縮方式與身分檔不納入內容 SHA。

更新檢查僅比較身分檔與清單的 `sha256`。下載後另驗 `package_sha256` 及實際內容 SHA。身分檔本身不是防竄改簽章，來源與 ID 仍須獨立核對。

下載網址會附加 GitHub 附件 ID。同名重新上傳後 ID 改變，避免 CDN 回傳舊版清單或 ZIP。
