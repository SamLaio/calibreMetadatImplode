import json
import sys
from html import escape
from textwrap import wrap

from qt.core import QDialog, QLabel, QTextCursor, Qt


DESCRIPTIONS = {
    'AI services from Anthropic, the makers of the Claude family of AI models.': '由開發 Claude 系列 AI 模型的 Anthropic 提供的 AI 服務。',
    'Grok AI services from xAI': 'xAI 提供的 Grok AI 服務',
    'AI services from LM Studio, when you want to run AI models yourself rather than rely on a third party provider.': 'LM Studio 提供的 AI 服務，可自行執行 AI 模型，無須依賴第三方供應商。',
    'Free of charge access to AI models hosted by NVIDIA': '免費使用 NVIDIA 代管的 AI 模型',
    'AI services from Ollama, when you want to run AI models yourself rather than rely on a third party provider.': 'Ollama 提供的 AI 服務，可自行執行 AI 模型，無須依賴第三方供應商。',
    'AI services from OpenRouter.ai. Allows choosing from hundreds of different AI models to query.': 'OpenRouter.ai 提供的 AI 服務。可從數百種 AI 模型中選擇要查詢的模型。',
    'AI services from OpenAI': 'OpenAI 提供的 AI 服務',
    'Generic OpenAI compatible AI services. Use this to connect calibre to self-hosted or third-party services that implement the OpenAI chat completions API.': '與 OpenAI 相容的通用 AI 服務。可讓 calibre 連線至實作 OpenAI 聊天補全 API 的自架或第三方服務。',
    'Venice AI: privacy focused, uncensored AI service': 'Venice AI，重視隱私且不審查內容的 AI 服務',
    'Generate covers for the books in your calibre library using AI': '使用 AI 為 calibre 書庫中的書籍製作封面',
    'Extract common e-book formats from archive files (ZIP/RAR/7z). Also try to autodetect if they are actually CBZ/CBR/CB7 files.': '從壓縮檔（ZIP/RAR/7z）中擷取常見的電子書格式，並嘗試自動偵測這些壓縮檔是否實為 CBZ/CBR/CB7 檔案。',
    'BIBTEX catalog generator': 'BIBTEX 書目產生器',
    'CSV/XML catalog generator': 'CSV/XML 書目產生器',
    'AZW3/EPUB/MOBI catalog generator': 'AZW3/EPUB/MOBI 書目產生器',
}

SMARTY = "Use Markdown's internal smartypants parser", '使用 Markdown 內建的 smartypants 剖析器'
TEXTILE_IN = 'Use the Textile markup language', '使用 Textile 標記語言'
TEXTILE_OUT = 'Textile formatted text', 'Textile 格式的文字'
ENCODING = 'Character encoding for the input HTML files. Common choices include: utf-8, cp1252, cp1251 and latin1.', '輸入 HTML 檔案的字元編碼。常用選項包括 utf-8、cp1252、cp1251 和 latin1。'
DYNAMIC = '{} depends on user interaction or generated content, so it cannot match anything in a document', '{} 取決於使用者互動或動態產生的內容，無法比對文件中的任何項目'
MISSING = 'You must specify a value for the tag to match', '請指定要比對的標籤值'
EMPTY = 'No actions', '沒有操作'
NO_ACTIONS = 'The rule has no actions', '此規則沒有任何操作'
INVALID = 'Invalid action', '無效的操作'
BROWSE = 'Click to browse to: {}', '按一下以瀏覽：{}'
AUTHOR = 'Author search links are disabled', '已停用作者搜尋連結'
NOTES = 'Show notes for: {}', '顯示 {} 的筆記'
FILES = 'Book files', '書籍檔案'
DERIVED = 'Click to see books with {0}: {1} (derived from {2})', '按一下以查看 {0} 為 {1} 的書籍（衍生自 {2}）'
DDG = 'DuckDuckGo search and Google cache', 'DuckDuckGo 搜尋與 Google 快取'
AMAZON = 'Amazon blocks attempts to download metadata from its servers by anything other than a web browser. So calibre uses a web browser running in the background to search Amazon for books. Alternately, calibre can use a search engine to find books on Amazon. Choose the option you prefer. Choosing the server automatically uses the web browser, falling back to a search engine if the browser cannot be used.', 'Amazon 會封鎖網頁瀏覽器以外的程式從其伺服器下載中繼資料，因此 calibre 會在背景執行網頁瀏覽器，從 Amazon 搜尋書籍。您也可以選擇讓 calibre 透過搜尋引擎尋找 Amazon 上的書籍。若選擇自動決定伺服器，會優先使用網頁瀏覽器，無法使用時再改用搜尋引擎。'


def plugin_description(index, text):
    plugin = index.data(Qt.ItemDataRole.UserRole)
    if not type(plugin).__module__.startswith('calibre.') or getattr(plugin, 'plugin_path', True) is not None:
        return text
    translated = DESCRIPTIONS.get(plugin.description)
    if translated:
        # 保留外掛名稱、作者與可能附加的停用狀態。
        title, separator, body = text.partition('\u2028')
        source = separator.join(wrap(plugin.description, 100))
        if separator and body.startswith(source):
            return title + separator + translated + body[len(source):]
    return text


def encoding_help(dialog):
    # HTML2ZIP 使用通用 QDialog，只處理內建外掛正在顯示的那個視窗。
    from calibre.ebooks.html.to_zip import HTML2ZIP
    frame = sys._getframe(1)
    while frame:
        if frame.f_code is HTML2ZIP.do_user_config.__code__ and frame.f_locals.get('config_dialog') is dialog:
            if type(frame.f_locals.get('self')) is HTML2ZIP:
                for label in dialog.findChildren(QLabel):
                    if label.parentWidget() is dialog and label.text() == ENCODING[0]:
                        label.setText(ENCODING[1])
            return
        frame = frame.f_back


def rule_help(box):
    editor = box.parentWidget()
    if (type(editor).__module__ != 'calibre.gui2.html_transform_rules' or type(editor).__name__ != 'RuleEdit'
            or hasattr(box, '_rule_help')):
        return
    title, msg = box.windowTitle(), box.msg.text()
    if title.endswith(EMPTY[0]) and msg == NO_ACTIONS[0]:
        text = EMPTY[1] + '\n' + NO_ACTIONS[1]
    elif msg == MISSING[0]:
        text = MISSING[1]
    elif title.endswith(INVALID[0]):
        text = INVALID[1]
    elif editor.match_type.currentData() == 'css' and msg == DYNAMIC[0].format(editor.current_query_widget.value):
        text = DYNAMIC[1].format(editor.current_query_widget.value)
    else:
        return
    # 錯誤訊息與標題會用於剪貼簿，譯文另列為純文字。
    box._rule_help = label = QLabel(box)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    label.setText(text)
    box.gridLayout.addWidget(label, box.gridLayout.rowCount(), 0, 1, box.gridLayout.columnCount())
    label.show()


def conversion_help(pair, *widgets):
    source, target = pair
    for widget in widgets:
        tip = widget.toolTip()
        translated = tip.replace(source, target).replace(source.replace('Textile ', 'Textile\n'), target)
        if translated != tip:
            widget.setToolTip(translated)


def translate_widget(widget, draw_combo):
    cls = type(widget)
    if cls.__module__ == 'calibre.gui2.preferences.plugins' and cls.__name__ == 'ConfigWidget':
        draw_combo(widget.plugin_view, plugin_description)
    elif cls.__module__ == 'calibre.gui2.convert.txt_input' and cls.__name__ == 'PluginWidget':
        items = widget.opt_markdown_extensions
        draw_combo(items, {'smarty': ('smarty - ' + SMARTY[0], 'smarty - ' + SMARTY[1])})
        conversion_help(SMARTY, items)
        conversion_help(TEXTILE_IN, widget.opt_formatting_type, widget.label_3)
    elif cls.__module__ == 'calibre.gui2.convert.txt_output' and cls.__name__ == 'PluginWidget':
        conversion_help(TEXTILE_OUT, widget.opt_txt_output_formatting, widget.label_4)
    elif cls.__module__ == 'calibre.gui2.metadata.config' and cls.__name__ == 'ConfigWidget':
        plugin = type(widget.plugin)
        if plugin.__module__ == 'calibre.ebooks.metadata.sources.amazon' and plugin.__name__ == 'Amazon':
            server = widget.widgets[1]
            draw_combo(server, {'ddg': DDG})
            for item in (server, widget.memory[1]):
                if item.toolTip().replace('\n', ' ') == AMAZON[0]:
                    item.setToolTip(AMAZON[1])
    elif cls is QDialog and widget.windowTitle().endswith(' HTML to ZIP'):
        encoding_help(widget)
    elif cls.__module__ == 'calibre.gui2.dialogs.message_box' and cls.__name__ == 'MessageBox':
        rule_help(widget)


def link_hint(view, pos):
    from calibre.ebooks.metadata.book.render import NO_SEARCH_LINK
    anchor = view.anchorAt(pos)
    kind, sep, key = anchor.partition(':')
    if kind not in ('action', 'notes') or not sep or len(key) > 8192:
        return
    try:
        data = json.loads(bytes.fromhex(key))
    except (ValueError, RecursionError):
        return
    if not isinstance(data, dict):
        return
    cursor = view.cursorForPosition(pos)
    if cursor.charFormat().anchorHref() != anchor:
        cursor.movePosition(QTextCursor.MoveOperation.NextCharacter, QTextCursor.MoveMode.KeepAnchor)
    fmt = cursor.charFormat()
    if fmt.anchorHref() != anchor:
        return
    tip = fmt.toolTip()
    value, url = data.get('value'), data.get('url')
    if kind == 'notes':
        if isinstance(value, str) and tip == NOTES[0].format(value):
            return NOTES[1].format(value)
        return
    action = data.get('type')
    if action == 'author' and url == NO_SEARCH_LINK and tip == AUTHOR[0]:
        return AUTHOR[1]
    if action == 'cc_url' and isinstance(url, str) and tip == BROWSE[0].format(url):
        return BROWSE[1].format(url)
    if action == 'path' and tip and cursor.block().text() == FILES[0]:
        return FILES[1] + ' — ' + tip
    if action == 'search' and 'original_value' in data and 'value' in data:
        original = data['original_value']
        prefix, suffix = DERIVED[0].format('{0}', value, original).split('{0}', 1)
        if tip.startswith(prefix) and tip.endswith(suffix):
            return DERIVED[1].format(tip[len(prefix):-len(suffix)], value, original)


def hint(watched, event):
    view = watched.parentWidget()
    cls = type(view)
    if cls.__module__ == 'calibre.gui2.book_details' and cls.__name__ == 'BookInfo' and watched is view.viewport():
        text = link_hint(view, event.pos())
        if text:
            return '<qt>' + escape(text) + '</qt>'
