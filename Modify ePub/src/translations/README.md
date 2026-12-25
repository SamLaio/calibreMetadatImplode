# 翻譯資源

若要協助翻譯 Modify ePub 或其他上游外掛，請至 [Transifex](https://www.transifex.com/projects/p/calibre-plugins/resources/) 選取對應的翻譯資源。

## 本倉庫正體中文

1.8.15.1 的正體中文涵蓋 127 個介面字串，包含內容相同的 `zh_TW.mo`、`zh_Hant.mo` 與 `zh_Hant_TW.mo`。正體中文僅收錄這三個編譯檔，未附正體中文 `.po` 來源。

官方語系 `.mo` 取自 1.8.15 發行包。`build_release.py` 對此外掛只封裝既有翻譯，不重新編譯。安裝包包含 `.mo`，排除 `.po`。更新正體中文編譯檔時須同步三個語系別名。
