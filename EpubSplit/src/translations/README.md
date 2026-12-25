# 翻譯資源

若要協助上游翻譯，請至 [Transifex](https://www.transifex.com/projects/p/calibre-plugins/resources/) 選取對應的外掛。

## 本倉庫正體中文

本倉庫版本 3.12.0.2 採用上游 3.12.0。原始碼保留 `zh_TW.po`，安裝包提供內容相同的 `zh_TW.mo`、`zh_Hant.mo` 與 `zh_Hant_TW.mo`。

`build_release.py` 對此外掛只封裝現有的 `.mo`，排除 `.po`。若要更新正體中文，請先編譯並同步三個語系檔。其他上游語系目前僅保留 `.po` 原始檔，使用前也須先編譯。
