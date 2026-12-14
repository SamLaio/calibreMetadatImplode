# Repository Conventions

This repository keeps several calibre plugins side by side. Follow these conventions when making changes:

- Keep each plugin in its existing top-level folder, with source code under `src/`.
- Preserve the current folder names, filenames, and release artifact names unless there is a clear reason to change them.
- Use `build_release.py` as the single release-packaging entry point.
- GitHub 為主要發行來源，Gitea 同步備份相同 commit、tag、Release 與附件，不另設 `test release` 流程。依當次授權完成提交、推送及發行時，兩邊使用同一版號與 ZIP；GitHub 使用 `dist/plugins.json`，Gitea 使用 `dist/gitea/plugins.json`，上傳附件名均為 `plugins.json`。Gitea 清單保留原套件身分與 SHA，僅改追蹤來源；補上或更新清單不另加版號。
- Keep generated output in `dist/` only.
- Do not commit build artifacts, Python bytecode, or cache directories.
- Exclude hidden files, `__pycache__`, and `.po` sources from release zips, matching the current build script behavior.
- Exclude self-developed `messages.pot` templates from release zips; preserve existing upstream packaging until that plugin is versioned for a packaging change.
- Prefer small, direct Python changes over adding new tooling or abstractions.
- Match the existing code style in `build_release.py`: standard library only, `pathlib.Path`, explicit helper functions, and straightforward control flow.
- Write release notes, release descriptions, and release summaries in Traditional Chinese; keep English only for upstream names, filenames, or quoted source text when necessary.
- 有上游來源的外掛，本倉庫版號一律採「完整上游基準版號.x」：完整保留上游所有數字段，不修改、截短或假設固定段數；最後另加一段本倉庫修訂次數，從 `.1` 起，同一上游基準每次本地改版依序遞增為 `.2`、`.3`。例如上游 `1.5.0.1.0`，本倉庫第二次修訂為 `1.5.0.1.0.2`。更換上游基準後，修訂次數從 `.1` 重新計算。程式宣告、介面、內外層 README、更新紀錄與發行說明必須一致；上游來源欄保留原始基準版號，歷史發行紀錄不回改。自有外掛及整合發行版號各自管理。
- 修改程式後、每次推送前，必須重新核對根目錄 README、受影響外掛的 README、更新紀錄，以及本次發行說明（若有），確認來源、作者、版號、修改點與實際程式一致；先補齊或更正說明，再提交與推送。外層 README 保留各外掛的簡介、來源、版號與簡短修改摘要總表；各外掛 README 保留用途、安裝操作、必要限制與來源，刪除冗長核對過程、重複聲明及不影響使用的細節。
- 各外掛子資料夾的 README.md 須以正體中文寫清楚用途、安裝、設定與使用方法。依實際介面列出設定入口、主要選項、建議值與儲存方式，並用一個常見情境逐步說明如何操作及確認結果。若無須設定或會自動執行，須明列啟用方式、觸發條件與結果查看位置。
- 每支外掛的 README.md 至少附一張實際介面截圖，搭配替代文字與圖說，放在相關操作步驟附近。無獨立視窗時，截取 calibre 中的操作入口或執行結果。使用測試資料，避免顯示私人書庫、帳號、權杖、金鑰或個人路徑。新圖存於該外掛的 docs/images/，以相對路徑引用，不放入 src/ 或安裝 ZIP。
- 功能、設定或介面變更時，同步更新受影響的說明與截圖，保留仍適用的上游操作說明。提交及推送前核對版號、安裝包名稱、下載連結、圖文與實際介面。若另有套件內 README，須同步核對操作文字，避免引用 ZIP 內沒有的圖片。
- 根目錄 README 的每張外掛表格（含簡介、修改摘要及相容性驗證表）均須在各自分類內，依外掛英文顯示名稱由 A 到 Z 排序，忽略大小寫與 Markdown 連結語法。新增或改名時同步調整各表。提交及推送前，核對同分類的簡介與修改摘要名稱及順序一致，對照 plugins.json 確認無重複或遺漏。相容性表只列已驗證的項目。
- 根目錄 CHANGELOG 格式慣例：每次發行僅一個 `## [v版本](https://github.com/SamLaio/calibreMetadatImplode/releases/tag/v版本) — YYYY-MM-DD`，直接連到相同版本的 GitHub Release；同次明細使用 `### 明細名稱` 與條列，不另立日期式二級標題。版本由新到舊排列；每次提交與推送前檢查整份標題、連結及層級一致。
- **提交、推送與發布必須分別取得使用者明確指示。** 預設只做本機修改、測試、版號與文件更新，以及輸出 `dist/` 測試包；不得自行 commit、push、建立或推送 tag、建立或發布 GitHub Release、上傳發行附件，或觸發發布流程。
- 「修改」「執行」「出一版」「本機測試版」「加版號」「更新 README／慣例」均不代表授權提交、推送或發布。只要求 commit 不得推定可以 push；只要求 push 不得推定可以 release。
- 授權只適用於使用者當次明確指定的改動與操作。先前某次的 `commit & push & release` 不會延續授權後續新改動；完成該次操作後，下一批改動一律回到本機模式，等候新的明確指示。使用者說「不要發布」時，該批改動不得推送或建立遠端發行。
- When publishing changes, always land the final commit on `main`: if work happens on a topic branch, merge it back into `main` first, then commit or finalize any release work from `main`, and only then push and create the release.

If you need to update a plugin, make the change inside that plugin's own folder and keep the rest of the repository untouched unless the change is shared.
