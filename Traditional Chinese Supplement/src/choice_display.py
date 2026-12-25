import re
from html import escape

from qt.core import QComboBox, QLabel, QStyledItemDelegate, Qt

from calibre_plugins.traditional_chinese_supplement.preferences import TWEAKS


# 只比對固定選項的內碼與原文，保留模型中的文字、排序與使用者輸入。
ART = {
    'default': ('Let the AI decide', '交由 AI 決定'),
    'anime': ('Anime', '動漫風'),
    'photorealistic': ('Photo realistic', '照片寫實風'),
    'digital-painting': ('Fantasy painting', '奇幻繪畫'),
    'comic': ('Comic book', '漫畫'),
    'watercolor': ('Watercolor', '水彩'),
    'pixel-art': ('Pixel art', '像素藝術'),
    'noir': ('Film noir', '黑色電影'),
}
PACE = {
    'long': ('Long (about 400-800 words)', '長篇（約 400 至 800 詞）'),
    'medium': ('Medium (about 250-450 words)', '中篇（約 250 至 450 詞）'),
    'short': ('Short (about 120-250 words)', '短篇（約 120 至 250 詞）'),
}
TONE = {
    'default': ('Let the AI decide', '交由 AI 決定'),
    'grimdark': ('Grimdark', '黑暗殘酷'),
    'heroic': ('Heroic', '英雄史詩'),
    'comedic': ('Comedic', '喜劇'),
    'cozy': ('Cozy', '溫馨'),
}
NARRATION = {
    'second-present': ('Second person, present tense', '第二人稱，現在式'),
    'third-past': ('Third person, past tense', '第三人稱，過去式'),
    'first-past': ('First person, past tense', '第一人稱，過去式'),
    'third-present': ('Third person, present tense', '第三人稱，現在式'),
}
MATCH = {
    'has_class': ('has class', '具有類別'),
    'not_has_class': ('does not have class', '不具有類別'),
}
ACTION_HELP = {
    'The specified HTML snippet is inserted after the opening tag. Note that only valid HTML snippets can be used without unclosed tags': '在起始標籤之後插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤',
    'The specified HTML snippet is inserted before the closing tag. Note that only valid HTML snippets can be used without unclosed tags': '在結束標籤之前插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤',
    'The specified HTML snippet is inserted before the opening tag. Note that only valid HTML snippets can be used without unclosed tags': '在起始標籤之前插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤',
    'The specified HTML snippet is inserted after the closing tag. Note that only valid HTML snippets can be used without unclosed tags': '在結束標籤之後插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤',
}


class DisplayDelegate(QStyledItemDelegate):
    def __init__(self, widget, choices):
        super().__init__(widget)
        self.choices = choices
        self.original = widget.itemDelegate()
        widget.setItemDelegate(self)
        if isinstance(widget, QComboBox):
            self.mode = widget.labelDrawingMode()
            widget.setLabelDrawingMode(QComboBox.LabelDrawingMode.UseDelegate)

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        if not index.isValid():
            return
        if callable(self.choices):
            option.text = self.choices(index, option.text)
        else:
            key = index.data(Qt.ItemDataRole.UserRole)
            pair = self.choices.get(key) if isinstance(key, str) else None
            if pair and option.text == pair[0]:
                option.text = pair[1]

    def restore(self):
        widget = self.parent()
        if widget is not None and widget.itemDelegate() is self:
            widget.setItemDelegate(self.original)
            if isinstance(widget, QComboBox):
                widget.setLabelDrawingMode(self.mode)
        self.deleteLater()


def tweak_name(index, text):
    tweaks = getattr(index.model(), 'tweaks', ())
    if 0 <= index.row() < len(tweaks):
        tweak = tweaks[index.row()]
        if text == tweak.name and tweak.var_names:
            entry = TWEAKS.get(tweak.var_names[0])
            if entry:
                return entry[0]
    return text


ENCODING = (
    'Specify the character encoding of the input document. If set this option will override any encoding declared '
    'by the document itself. Particularly useful for documents that do not declare an encoding or that have '
    'erroneous encoding declarations. Ignored for TXTZ input, which is always read as UTF-8.'
)
ENCODING_HELP = (
    '<div>指定輸入文件的字元編碼。設定後會取代文件本身宣告的編碼，尤其適用於未宣告編碼或編碼宣告有誤的文件。'
    'TXTZ 一律以 UTF-8 讀取，不受此選項影響。</div>'
)
SIZE = r'(\d+(?:\.\d+)? [KMGTPEZY]?B)'
TRANSFER = re.compile(rf'Transferring (.+) to device \({SIZE} of {SIZE}\)')


def job_status(index, text):
    if index.column() != 1 or not (text.startswith(('Transferring ', 'Processing book: ')) or text == 'NCX for descriptions'):
        return text
    source = index.model().mapToSource(index)
    if not source.isValid():
        return text
    job = source.model().row_to_job(source.row())
    if text != getattr(job, 'status_text', None):
        return text
    if text == 'NCX for descriptions':
        from calibre.gui2.jobs import ParallelJob
        return '書籍簡介的 NCX' if isinstance(job, ParallelJob) and job.name == 'gui_catalog' else text
    from calibre.gui2.device import DeviceJob
    if not isinstance(job, DeviceJob):
        return text
    if text.startswith('Processing book: ') and ' by ' in text:
        # 書名與作者都可能含有 by，完整保留原文。
        return '正在處理書籍：' + text.removeprefix('Processing book: ')
    match = TRANSFER.fullmatch(text)
    if match:
        return '正在傳送 {} 至裝置（已傳送 {}，共 {}）'.format(*match.groups())
    return text


def news_category(index, text):
    if not index.parent().isValid() and ' (' in text:
        from calibre.web.feeds.recipes.model import NewsCategory
        category = index.model().root.children[index.row()]
        if isinstance(category, NewsCategory) and '_' in category.category and category.cdata.endswith(')'):
            language, sep, country = category.cdata[:-1].rpartition(' (')
            if sep:
                return text.replace(category.cdata, f'{language}（{country}）', 1)
    return text


def search_hint(widget):
    cls = type(widget)
    if cls.__module__ != 'calibre.gui2.search_box':
        return
    if cls.__name__ == 'SearchLineEdit' and not widget.toolTip():
        widget = widget.parentWidget()
    if type(widget).__name__ != 'SearchBox2':
        return
    msg = widget.toolTip()
    if msg.startswith('Invalid regular expression: '):
        pattern, sep, error = msg.removeprefix('Invalid regular expression: ').rpartition(' with error: ')
        if sep:
            return f'<p>無效的正規表示式：{escape(pattern)}，錯誤為 {escape(error)}</p>'
    elif msg.startswith('Date out of range: '):
        return '<p>日期超出範圍：' + escape(msg.removeprefix('Date out of range: ')) + '</p>'
    elif msg.startswith('Non-numeric value in column '):
        field, sep, value = msg.removeprefix('Non-numeric value in column ').partition(': ')
        if sep:
            return f'<p>欄位 {escape(field)} 含有非數值資料：{escape(value)}</p>'


def translate_widget(widget, draw_combo):
    cls = type(widget)
    if cls.__module__ == 'calibre.gui2.cyoa.world' and cls.__name__ == 'WorldEditWidget':
        for attr, choices in (('art_style_combo', ART), ('pace_combo', PACE), ('tone_combo', TONE),
                              ('narration_combo', NARRATION)):
            draw_combo(getattr(widget, attr, None), choices)
    elif cls.__module__ == 'calibre.gui2.preferences.tweaks' and cls.__name__ == 'ConfigWidget':
        view = getattr(widget, 'tweaks_view', None)
        if view is not None and hasattr(view.model(), 'tweaks'):
            draw_combo(view, tweak_name)
    elif cls.__module__ == 'calibre.gui2.jobs' and cls.__name__ == 'JobsDialog':
        draw_combo(widget.jobs_view, job_status)
    elif cls.__module__ == 'calibre.gui2.dialogs.scheduler' and cls.__name__ == 'SchedulerDialog':
        draw_combo(widget.recipes, news_category)
    elif cls.__module__ == 'calibre.gui2.preferences.look_feel_tabs.main_interface' and cls.__name__ == 'MainInterfaceTab':
        draw_combo(widget.opt_language, {'sr@latin': ('Serbian (Latin)', '塞爾維亞文（拉丁字母）')})
    elif cls.__module__ == 'calibre.gui2.convert.look_and_feel' and cls.__name__ == 'LookAndFeelWidget':
        if getattr(widget.opt_input_encoding, '_help', None) == ENCODING:
            for child in (widget.opt_input_encoding, widget.label_3):
                if ' '.join(child.toolTip().split()) == '<div>' + ENCODING + '</div>':
                    child.setToolTip(ENCODING_HELP)
                if ' '.join(child.whatsThis().split()) == '<div>' + ENCODING + '</div>':
                    child.setWhatsThis(ENCODING_HELP)
    elif cls.__module__ == 'calibre.gui2.dialogs.message_box' and cls.__name__ == 'MessageBox':
        parent = type(widget.parent())
        if (parent.__module__ == 'calibre.gui2.preferences.server' and parent.__name__ == 'NewUser'
                and not hasattr(widget, '_password_explanation')
                and widget.msg.text() == 'The password must not contain control characters, line breaks or invisible formatting characters'):
            # 錯誤報告和驗證仍使用原始訊息。
            layout = widget.gridLayout
            label = widget._password_explanation = QLabel('密碼不得包含控制字元、換行符號或隱藏的格式字元', widget)
            layout.addWidget(label, layout.rowCount(), 0, 1, layout.columnCount())
            label.show()
    elif cls.__module__ == 'calibre.gui2.html_transform_rules':
        if cls.__name__ == 'RuleEdit':
            draw_combo(widget.match_type, MATCH)
        elif cls.__name__ == 'TagAction':
            label = widget.action_desc
            text = ACTION_HELP.get(label.text())
            if text:
                label.setText(text)
