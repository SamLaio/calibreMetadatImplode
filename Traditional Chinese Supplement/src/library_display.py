import re

from calibre.utils.localization import _
from qt.core import QLabel, Qt

from calibre_plugins.traditional_chinese_supplement.catalog_921 import GUI_TEXT


CHECKS = {
    'malformed_formats': ('Malformed formats', '格式資料有誤'),
    'malformed_paths': ('Malformed book paths', '書籍路徑格式有誤'),
}
RESTORED = 'Restoring the database succeeded with some warnings click "Show details" to see the details. %s'
NOTES = {
    r'Failed to read from document for [^\t]+ with error: ': '無法讀取筆記文件',
    r'Failed to parse document for: [^\t]+ with error: ': '無法解析筆記文件',
    r'The item [^\t]+ does not exist in the [^\t]+ column in the restored database, '
    r'its notes will be restored if the item is created again': '還原後的資料庫中沒有此項目，重新建立後會還原其筆記',
    r'Some resources for [^\t]+ were missing': '缺少部分筆記資源',
    r'Failed to set note for [^\t]+ with error: ': '無法設定筆記',
    r'Failed to preserve the notes for [^\t]+ with error: ': '無法保留筆記',
}
SSL_ERRORS = {
    'An SSL certificate file is set but no SSL private key file is set (the ssl_keyfile option). '
    'Either set the private key file as well or remove the certificate file, to use HTTPS both must be set.':
        '已設定 SSL 憑證檔，但尚未設定私鑰檔（ssl_keyfile 選項）。請一併設定私鑰檔，或移除憑證檔設定。使用 HTTPS 必須同時設定這兩個檔案。',
    'An SSL private key file is set but no SSL certificate file is set (the ssl_certfile option). '
    'Either set the certificate file as well or remove the private key file, to use HTTPS both must be set.':
        '已設定 SSL 私鑰檔，但尚未設定憑證檔（ssl_certfile 選項）。請一併設定憑證檔，或移除私鑰檔設定。使用 HTTPS 必須同時設定這兩個檔案。',
}


def restore_hint(box):
    if box.det_msg.toolTip() or not box.msg.text().startswith((GUI_TEXT[RESTORED] % '', _(RESTORED) % '')):
        return
    # 原生報告以定位字元串接多則筆記警告，僅在該段落提供說明。
    notes = box.det_msg.toPlainText().partition('\n\n' + _('Failed to restore notes for the following items:\n'))[2]
    hints = [hint for pattern, hint in NOTES.items() if re.search('\t' + pattern, notes)]
    if hints:
        box.det_msg.setToolTip('\n'.join(hints))


def error_hint(box, title):
    msg = box.msg.text()
    if title == _('Failed'):
        if (msg == 'The Kobo database is corrupted - See details'
                and box.det_msg.toPlainText().startswith('The database on your Kobo has text that is not valid,')):
            return 'Kobo 資料庫已損毀，請查看詳細資料。'
    elif title == _('Failed to start Content server'):
        prefix = _('Could not start the Content server. Error:\n\n%s') % ''
        if msg.startswith(prefix):
            error = msg[len(prefix):]
            if (error.startswith('Failed to load the SSL certificate file: ') and ' and private key file: ' in error
                    and '. Make sure both files exist, are in PEM format and that the private key matches the certificate. Error: ' in error):
                return '無法載入 SSL 憑證檔和私鑰檔。請確認兩個檔案都存在、皆為 PEM 格式，且私鑰與憑證相符。'
            return SSL_ERRORS.get(error)
    elif msg.endswith('\n' + _('Catalog generation terminated.')):
        body = msg.removesuffix('\n' + _('Catalog generation terminated.'))
        if (title == _('No books available to catalog')
                and body == _('No genres to catalog.\n') + "Check 'Excluded genres' regex in the E-book options.\n"):
            return '沒有可建立書目的類別。請檢查電子書選項中「排除的類別」的正規表示式。'
        if (title == _('No books available to include in catalog')
                and body == "No books to catalog.\nCheck 'Excluded books' rules in the E-book options.\n"):
            return '沒有可建立書目的書籍。請檢查電子書選項中「排除的書籍」規則。'
        if title == _('Author sort mismatch') and re.fullmatch(
                r"<p>Inconsistent author sort values for author<br/>'([^<>]*)':</p><p><center><b>[^<>]*</b> != "
                r"<b>[^<>]*</b></center></p><p>Unable to build MOBI catalog\.<br/>Select all books by '\1', "
                r"apply correct Author Sort value in Edit Metadata dialog, then rebuild the catalog\.<p>", body):
            return '同一作者的排序值不一致，無法建立 MOBI 書目。請選取該作者的所有書籍，在「編輯中繼資料」中套用正確的作者排序值，再重新建立書目。'


def translate_widget(widget, draw_combo):
    cls = type(widget)
    if cls.__module__ == 'calibre.gui2.dialogs.check_library' and cls.__name__ == 'CheckLibraryDialog':
        def category(index, text):
            if index.column() == 0 and not index.parent().isValid():
                for key, (source, translated) in CHECKS.items():
                    if text == source and widget.top_level_items.get(key) is widget.log.itemFromIndex(index):
                        return translated
            return text
        draw_combo(widget.log, category)
    elif cls.__module__ == 'calibre.gui2.dialogs.message_box' and cls.__name__ == 'MessageBox':
        title = widget.windowTitle()
        if title == _('WARNING:') + ' ' + _('Success'):
            restore_hint(widget)
        elif title.startswith(_('ERROR:') + ' ') and not hasattr(widget, '_library_explanation'):
            hint = error_hint(widget, title.removeprefix(_('ERROR:') + ' '))
            if hint:
                # 複製報告會讀取原始標題、訊息與詳細資料。
                label = widget._library_explanation = QLabel(hint, widget)
                label.setTextFormat(Qt.TextFormat.PlainText)
                label.setWordWrap(True)
                layout = widget.gridLayout
                layout.addWidget(label, layout.rowCount(), 0, 1, layout.columnCount())
                label.show()
