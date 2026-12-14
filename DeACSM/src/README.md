# DeACSM 0.0.16.1

拿到 `.acsm` 時，先用 **DeACSM**。這個小檔案包含向 Adobe 內容伺服器領取書籍所需的資料。把它加入 calibre 後，外掛會依購買或借閱授權下載 EPUB 或 PDF。實際格式由供應商決定，檔案仍可能受 Adobe DRM 保護。

## 安裝與開啟設定

1. 下載 [DeACSM.zip](https://github.com/SamLaio/calibreMetadatImplode/releases/latest/download/DeACSM.zip)，保留 ZIP 原樣。
2. 在 calibre 的「偏好設定 → 外掛 → 從檔案載入外掛」選取 ZIP，確認安裝並重新啟動 calibre。也可使用外掛中心的「從檔案安裝」。
3. 回到「偏好設定 → 外掛」，搜尋 `DeACSM`，選取後按「設定外掛」。先看「帳號資訊」。已有正確授權時可直接跳到備份與匯入。

## 第一次設定要選哪一項？

請依自己的情況選一種方式，避免重複啟用。已有授權時，可用的按鈕會改變。

| 目前狀況 | 操作 |
| --- | --- |
| 電腦上的 Adobe Digital Editions（ADE）已能閱讀這批書 | 按「從 ADE 匯入啟用資料（Windows）」。macOS 或 Linux 上會顯示對應的 macOS 或 Wine 選項。匯入後核對帳號。 |
| 以前用 DeACSM 備份過授權 | 按「匯入啟用資料備份（ZIP）」，選取先前匯出的 `adobe_account_backup*.zip`。請勿選外掛安裝包。 |
| 有 Adobe ID，這台電腦還沒啟用 | 按「連結 ADE 帳號」，選擇帳號提供者並登入。此方式會占用一次啟用額度。若詢問模擬的 ADE 版本，一般可先保留預設值。 |
| 沒有帳號，且供應商允許匿名授權 | 按「建立匿名授權」。這批書可能綁定這次授權，請立即備份。日後連結 Adobe ID 有限制，請勿假設換機後可重新領取。 |

完成後按「確定」並套用偏好設定。若按鈕沒有更新，關閉設定頁再開啟，確認「帳號資訊」顯示預期帳號或匿名授權。

## 備份與日常使用

1. **先備份授權。** 按「匯出帳號啟用資料」，把 ZIP 存到安全位置。換機復原使用這份 ZIP。「匯出帳號加密金鑰」產生的是 `.der`，無法用來還原帳號。兩種檔案都不要公開。
2. **加入書籍。** 從書店或圖書館下載有效的 ACSM，保留原檔。連上網路後，在 calibre 主視窗按「加入書籍」選擇該檔，或將它拖進書庫。外掛會自動執行，沒有獨立的下載按鈕。
3. **核對結果。** 等工作結束後選取該書，查看書籍詳細資料的「格式」。出現 EPUB 或 PDF 表示已取得書檔。若仍有閱讀限制，請使用已獲授權的閱讀器。若同時裝有 DeDRM，取得書檔後才會進入後續匯入處理。
4. **歸還借閱書。** 回到設定按「顯示借閱書籍」，選取書籍，按箭頭並等候成功訊息。紅色叉號只刪除本機紀錄，不能歸還。未授權或清單為空時按鈕會停用。

已連結具名帳號且需要在實體閱讀器閱讀時，接上 USB，按「透過 USB 授權電子書閱讀器」，選取閱讀器的磁碟根目錄。只有能經 USB 存取 `.adobe-digital-editions` 目錄的裝置適用。

## 建議保留的設定

| 選項 | 預設 | 何時調整 |
| --- | --- | --- |
| 成功取得書籍後通知 ACS 伺服器 | 開 | 借閱及還書時請保持開啟。 |
| 啟用詳細除錯紀錄 | 關 | 僅在排錯時暫開。紀錄可能包含帳號與金鑰，請勿直接分享。 |
| 成功匯入後刪除 ACSM 檔案 | 關 | 屬實驗功能，匯入失敗仍可能刪除原檔。無法重新下載時請保持關閉。 |

## 只看到 ACSM 或領取失敗

先核對外掛已啟用、帳號與原領書帳號相同、網路正常、借閱未到期。若原連結已失效，請回供應商取得新檔。已用其他帳號領取的書，請先向供應商確認授權，避免反覆建立新授權。

## 來源與版本

本庫修訂版加入正體中文設定、借閱管理及部分提示，部分上游訊息仍為英文。

取自 Leseratte10 的 [DeACSM 0.0.16](https://github.com/Leseratte10/acsm-calibre-plugin/releases/tag/v0.0.16)，採 GPL v3。原包 DeACSM_0.0.16.zip 的 SHA-256 為 `b5f61ba27b9f5bcea57c1fb23d36cbc1bd8910a1f33af09375bbee3651870b50`。

## 上游原文

# Calibre ACSM Input plugin

This is a Calibre plugin that allows you to turn ACSM files into EPUB or PDF files without the need for Adobe Digital Editions. 
It is a full Python reimplementation of libgourou by Grégory Soutadé (http://indefero.soutade.fr/p/libgourou/).

<details>
  <summary>ACSM Input Plugin for Calibre - Copyright (c) 2021-2022 Leseratte10</summary>

```
ACSM Input Plugin for Calibre (DeACSM) / acsm-calibre-plugin
Copyright (c) 2021-2022 Leseratte10

This software is a Python reimplementation of the C++ library 
"libgourou" by Grégory Soutadé which is under the LGPLv3 or later 
license (http://indefero.soutade.fr/p/libgourou/).

I have no idea whether a reimplementation in another language counts 
as "derivative use", so just in case it does, I'm putting this project 
under the GPLv3 (which is allowed in the LGPLv3 license) to prevent any 
licensing issues. 

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.

See the "LICENSE" file for a full copy of the GNU GPL v3.
```

</details>


## Setup

Download the plugin and import it into Calibre, then open the plugin settings. The plugin should display "Not authorized for any ADE ID". You now have multiple options to authorize the plugin: 

- You can click on "Link to ADE account" and enter your AdobeID credentials to link your Calibre installation to your AdobeID account. This uses up one of your available activations. 
- You can click on "Create anonymous authorization" to create an anonymous authorization. Make sure to create backups of that authorization. 
- If you have ADE installed and activated on your machine, you can click "Import activation from ADE" to clone the existing activation from your ADE installation. 
- If you have used this plugin before, you can click on "Import existing activation backup" to import a previously created activation backup (ZIP) file to restore an activation. This functionality can also be used to clone one activation to multiple computers. 

During authorization, the plugin may ask you for the ADE version to emulate. Usually you can leave this setting as it is (ADE 2.0.1).

After you've activated the plugin, make a backup of the activation using the "Export account activation data". Then click "Export account encryption key" and import the resulting file into the DeDRM plugin for DRM removal. If you're using noDRM's fork of the DeDRM plugin, this step will happen automatically. If you don't have the DeDRM plugin set up (or you're not using noDRM's fork and didn't import the key file) you will not be able to read the downloaded books in Calibre due to the DRM.

Once that's done, download an ACSM file from Adobe's test library and see if you can import it into Calibre: https://www.adobe.com/de/solutions/ebook/digital-editions/sample-ebook-library.html 

IMPORTANT: 

- I would suggest creating a new dummy AdobeID to use for Calibre so just in case Adobe detects this and bans you, you don't lose your main AdobeID. 
- Combined with that I suggest using the DeDRM plugin to make sure that losing your AdobeID doesn't also mean you'll lose access to all your eBooks. 
- If you use an anonymous authorization, make sure you make backups of the activation data. 
- If you use an anonymous authorization, you have the ability to copy that authorization into an AdobeID account at a later time (by clicking "Connect anonymous auth to ADE account"). This is useful if you have books linked to your authorization that you want to read elsewhere. Same restrictions as with ADE apply - you can only do this ONCE per AdobeID, and only if the AdobeID hasn't been in use elsewhere yet.
- This software is not approved by Adobe. I am not responsible if Adobe detects that you're using nonstandard software and bans your account. Do not complain to me if Adobe bans your main ADE account - you have been warned. 

## Returning books

If a book is marked as returnable (like a library book), you can "return" it to the library using this plugin. 
Just open the plugin settings, click "Show loaned books" (the option is only visible if you have at least one loaned book that's been downloaded with this plugin), select the book, then click the arrow button to return. Or click the "X" button to just remove the loan record from the list without returning the book.

This makes the book available for someone else again, but it does not automatically get deleted from your Calibre library - you are responsible for doing that after returning a book.

Note: You can only return books that you downloaded with version 0.0.9 (or newer) of this plugin. You cannot return books downloaded with ADE or with earlier versions of this plugin.

## Authorizing eReaders

As of v0.0.16, the plugin can also authorize an eReader connected to the Computer through USB. For now, this only works with devices that export their `.adobe-digital-editions` folder through USB. In order to authorize such an eReader, just open the plugin settings and click "Authorize eReader over USB" (only available if the plugin is authorized with an AdobeID). Then select the eReader in the folder selection dialog. This process does not work with eReaders relying on a specific USB driver for the ADE connection such as the Sony PRS-T2 (and probably some other older Sony devices). 

Right now, this process is fairly experimental, and I've only tested this with a Pocketbook reader so far.

Note that this process will use up one of your six mobile/tethered eReader authorizations on your AdobeID. While it is possible to clone a computer activation by exporting it on one computer and importing it on another, this is not possible with eReader authorizations. 

## Standalone version

In the folder "calibre-plugin" in this repo (or inside the Calibre plugin ZIP file) there's some scripts that can also be used standalone without Calibre. If you want to use these, you need to extract the whole ZIP file. 

- `register_ADE_account.py` can be used to authorize a computer with an ADE account. This creates the three files `activation.xml`, `device.xml` and `devicesalt`. These files are in the same format as the ones for the Calibre computer authorization (inside the `plugins/DeACSM/account/` folder). A ZIP activation export from Calibre will also contain these three files.
- `fulfill.py` can be used - with valid ADE account files in the same folder - to turn an URLLink.acsm file into an eBook. 
- `get_key_from_Adobe.py` can be used to contact the Adobe server and download the DER key file for a given AdobeID to import into a DeDRM plugin. Just input your credentials and this script will output the DER file that can be used with DeDRM to decrypt books for this AdobeID. This works independantly from the account activation files or from this plugin, so it's a good way to get your AdobeID decryption key, especially if you're on Linux and it's too difficult to export the keys from ADE running inside Wine. This process does not use up one of your six device activations.

Though, generally it's recommended to use the Calibre plugin instead of these standalone scripts. Except for maybe the `get_key_from_Adobe.py` script if you want to remove DRM from existing eBooks without having to extract the key from ADE.

## To-Do list for the future?

- Support to copy an authorization from the plugin to an ADE install
- Support for multiple independant authorizations (with an easy way to switch between them)
- Import a JoinedAccount authorization from ADE (ADE2.0+)
- Import multiple account authorizations from ADE (ADE2.0+)
- Support to add an AdobeID to an eReader without replacing the existing one
- Support for Adobe's "auth" download method instead of the "simple" method (ADE2.0+)
- Support the JoinAccounts, ActivateLinkedAccounts and GetCredentialList functions to allow for merged AdobeIDs (ADE2.0+)
- Support the SyncToDevice function to auto-download new books from ADE into Calibre (ADE4.0+)
- Add small link in settings window that will open a popup with all the expert stuff like de-auth and account joining.
- ...
