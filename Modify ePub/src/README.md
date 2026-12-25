# Modify ePub

本倉庫版本 **1.8.15.1**。作者 **Grant Drake、Robert L. Hood、Leigh Parry 與 Charles Haley**。GPL v3。最低 calibre **3.48.0**。包含正體中文、封面處理與 CSS 邊距修正。[查看操作步驟與介面截圖](https://github.com/SamLaio/calibreMetadatImplode/blob/main/Modify%20ePub/README.md)。

[![MobileRead][mobileread-image]][mobileread-url]
[![更新紀錄][changelog-image]][changelog-url]
[![授權][license-image]][license-url]
[![calibre 版本][calibre-image]][calibre-url]
[![狀態][status-image]][status-image]

## 用途與操作

Modify ePub 可直接修改所選 EPUB 的部分內容，避免重新轉檔時改寫其他樣式、邊距、檔案分割或目錄結構。需要先找出適合處理的書籍時，可搭配 [Quality Check](https://www.mobileread.com/forums/showthread.php?t=125428)。

1. 在 calibre「偏好設定 → 外掛 → 從檔案載入外掛」選取 `Modify ePub-zh_TW-release.zip`，重啟 calibre。若工具列沒有按鈕，請到「偏好設定 → 工具列與選單」加入。
2. 先備份書籍並保留儲存前確認。選取一本測試用的 EPUB，開啟 Modify ePub，按「全部清除」，再勾選「新增/替換後設資料扉頁」。
3. 按「確定」，查看記錄並確認回寫。開啟書籍，檢查簡介頁的位置。新增時預設放在書首或可辨識的封面之後。「將扉頁置於書末」只影響新增的頁面，替換既有新版 calibre 簡介頁時會保留原位置。

## 來源與開發

上游版本為 1.8.15。更多操作細節見[上游使用指南](https://github.com/kiwidude68/calibre_plugins/wiki/Modify-ePub)與[原始討論串](https://www.mobileread.com/forums/showthread.php?t=134249)。參與開發前，請參閱[上游專案](https://github.com/kiwidude68/calibre_plugins)的 `README.md` 與 `CONTRIBUTING.md`。本地修訂見[更新紀錄](./CHANGELOG.md)。

[mobileread-image]: https://img.shields.io/badge/MobileRead-Plugin%20Thread-blue?logo=data:image/x-icon;base64,AAABAAEAEBAAAAEAIABoBAAAFgAAACgAAAAQAAAAIAAAAAEAIAAAAAAAQAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAns32/zqT5v8SeeD/Enng/xJ54P8SeeD/LYvl/3+78v8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAZazv/xJ54P8SeeD/Enng/zqT5v9Jm+n/HoLi/xJ54P8SeeD/OpPm/wAAAAAAAAAAAAAAAAAAAAAAAAAAzub7/xJ54P8SeeD/Enng/4/D9P/p6en/0tLS/8Tc8P8SeeD/Enng/xJ54P+Pw/T/AAAAAAAAAAAAAAAAAAAAAL3e+v8SeeD/Enng/xJ54P+93vr/Wlpa/zc3N/8AAAAAEnng/xJ54P8SeeD/f7vy/wAAAAAAAAAAAAAAAAAAAAAAAAAAHoLi/xJ54P8SeeD/T3+r/yQkJP9+jpz/Zazv/xJ54P8SeeD/Enng/73e+v8AAAAAAAAAAAAAAAAAAAAAz8Kt/66uof+Gj4L/ho+C/5SKb/+Vh2j/ho+C/4aPgv+Gj4L/ho+C/5OVgv+6qYP/yryi/wAAAAAAAAAAp5BW/6eQVv+nkFb/p5BW/6eQVv+nkFb/p5BW/6eQVv+nkFb/p5BW/6eQVv+nkFb/p5BW/6eQVv8AAAAA6ePb46eQVv+nkFb/p5BW/6eQVv+nkFb/xLWY/8/Crf/Pwq3/vq6N/7qogv+6qIL/uqiC/7qogv+nkFb/5uDW/+bg1v+nkFb/p5BW/6eQVv+nkFb/p5BW/+zn4f///////////8zMzP92dnb/VFRU/9nZ2f//////taJ5/8/Crf/m4Nb/p5BW/6eQVv+nkFb/p5BW/6eQVv/m4Nb////////////MzMz/k5OT/8zMzP/z8/P//////8S1mP/EtZj/5uDW/6eQVv+nkFb/p5BW/6eQVv+nkFb/oZ6Z/5OTk//m5ub/////////////////8/Pz/3Z2dv9xcHD/j4h7/9rRwf+nkFb/p5BW/6eQVv+nkFb/VVNP/8zMzP/z8/P/dnZ2/9nZ2f///////////5OTk//z8/P//////3Rxa//Pwq3/p5BW/6eQVv+nkFb/p5BW/2FgYP///////////76+vv/MzMz///////////+ioqL/oqKi/76+vv91b2X/z8Kt/6eQVv+nkFb/p5BW/6eQVv+JfWX/bGtq/4WFhf+FhYX//////////////////////76+vv++vr7/taJ5/8/Crf+nkFb/p5BW/6eQVv+nkFb/p5BW/8m7ov//////+Pb1/+bg1v/g2Mz/z8Kt/8/Crf+6qIL/uqiC/6eQVv/m4Nb/uqmD/7qpg/+nkFb/p5BW/6eQVv+nkFb/rZZh/7qpg/+/r43/z8Kt/8/Crf/m4NYd5uDWVQAAAAAAAAAA8A8AAOAHAADAAwAAwEMAAOADAADAAQAAgAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMAAA==
[mobileread-url]: https://www.mobileread.com/forums/showthread.php?t=154371

[changelog-image]: https://img.shields.io/badge/History-CHANGELOG-blue.svg
[changelog-url]: CHANGELOG.md

[license-image]: https://img.shields.io/badge/License-GPL-yellow.svg
[license-url]: https://www.gnu.org/licenses/gpl-3.0.en.html

[calibre-image]: https://img.shields.io/badge/calibre-3.48.0-green
[calibre-url]: https://www.calibre-ebook.com/

[status-image]: https://img.shields.io/badge/Status-Stable-green
