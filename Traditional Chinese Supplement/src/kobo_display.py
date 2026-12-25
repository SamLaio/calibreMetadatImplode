from qt.core import QAbstractButton, QGroupBox, QLabel, Qt


KOBO = 'calibre.devices.kobo.kobotouch_config'
LABELS = {
    'Modify CSS of books sent to the device': '修改傳送至裝置的書籍 CSS',
    '&Clear all CSS': '清除所有 CSS(&C)',
    'Use Kobo viewer for EPUB books': '使用 Kobo 閱讀器開啟 EPUB 書籍',
    '\xa0\xa0Template to decide conversion:': '\xa0\xa0判斷是否轉換的範本：',
    'Enable/disable hyphenation in KEPUB books': '啟用或停用 KEPUB 書籍的斷字功能',
    'Turn off all hyphenation': '完全停用斷字',
    'Minimum word length to hyphenate:': '允許斷字的最短單字長度：',
    'Minimum characters before hyphens:': '連字號前的最少字元數：',
    'Minimum characters after hyphens:': '連字號後的最少字元數：',
    'Maximum consecutive hyphenated lines:': '最多連續斷字行數：',
    'Delete empty collections': '刪除空的收藏集',
    'Force series ID': '強制統一系列識別碼',
    'Series number template:': '系列編號範本：',
    'Upper:': '上限：',
    'Lower:': '下限：',
}
ESTIMATES = {'Upper estimate': '預估上限', 'Lower estimate': '預估下限'}


def model_text(index, text):
    # 型號名稱與 CSS 共用一筆資料，只在繪製第一列時顯示中文。
    if index.row() == 0 and text == 'All models':
        data = index.data(Qt.ItemDataRole.UserRole)
        if isinstance(data, tuple) and len(data) == 2:
            model = data[0]
            if getattr(model, 'vendor_id', None) == getattr(model, 'product_id', None) == -1:
                return '所有型號'
    return text


def translate_widget(widget, draw_combo):
    kind = type(widget)
    if kind.__module__ == KOBO and kind.__name__ == 'KOBOTOUCHConfig':
        tab = widget.indexOf(widget.tab3)
        if tab >= 0 and widget.tabText(tab) == 'Hyphenation':
            widget.setTabText(tab, '斷字')
        for cls in (QLabel, QGroupBox, QAbstractButton):
            for child in widget.findChildren(cls):
                if type(child.parent()).__module__ != KOBO:
                    continue
                text = child.title() if cls is QGroupBox else child.text()
                if text in LABELS:
                    if cls is QGroupBox:
                        child.setTitle(LABELS[text])
                    else:
                        child.setText(LABELS[text])
        draw_combo(widget.tab4.modify_css_options.dev_list, model_text)
    elif kind.__module__ == 'calibre.gui2.dialogs.message_box' and kind.__name__ == 'MessageBox':
        editor = widget.parent()
        if type(editor).__module__ != KOBO or type(editor).__name__ != 'TemplateConfig':
            return
        # 複製報告會使用視窗標題及錯誤內文，僅在原訊息下方補充中文。
        name = editor.name
        if (name in ESTIMATES and widget.windowTitle().endswith('Invalid template for ' + name)
                and not hasattr(widget, '_kobo_explanation')):
            layout = widget.gridLayout
            label = widget._kobo_explanation = QLabel(ESTIMATES[name] + '的範本無效', widget)
            layout.addWidget(label, layout.rowCount(), 0, 1, layout.columnCount())
            label.show()
