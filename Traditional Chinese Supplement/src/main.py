from html import unescape

from qt.core import QAction, QApplication, Qt
from calibre.gui2.tweak_book.plugin import Tool
from calibre_plugins.traditional_chinese_supplement.ui import TranslationFilter


def translate_editor_checks(hooks):
    from calibre.gui2.tweak_book import check
    from calibre_plugins.traditional_chinese_supplement.diagnostic_strings import diagnostic_text

    if not hasattr(check, 'Delegate') or not hasattr(check.Check, 'error_for_item'):
        return
    original_style = check.Delegate.initStyleOption
    original_selection = check.Check.current_item_changed

    def style(delegate, option, index):
        original_style(delegate, option, index)
        # 只改本次繪製用的文字，清單資料及複製的報告沿用原文。
        error = index.data(Qt.ItemDataRole.UserRole)
        msg = getattr(error, 'msg', None)
        if isinstance(msg, str) and option.text.startswith(msg + '\xa0'):
            option.text = diagnostic_text(msg) + option.text[len(msg):]

    def selection(panel, *args):
        original_selection(panel, *args)
        # 已開啟的面板可能仍連著卸載前的 Qt 訊號。
        if check.Check.current_item_changed is not selection:
            return
        error = panel.error_for_item(panel.items.currentItem())
        help_text = getattr(error, 'HELP', None)
        if not isinstance(help_text, str) or not help_text:
            return
        source = unescape(help_text)
        if getattr(error, 'css_rule_id', None) and isinstance(error.msg, str) and source.startswith(error.msg + '.'):
            source = error.msg
        translated = diagnostic_text(source)
        if translated != source:
            cursor = panel.help.document().find(source)
            if (not cursor.isNull() and cursor.selectedText() == source
                    and cursor.selectionStart() == cursor.block().position() and not cursor.charFormat().isAnchor()):
                cursor.insertText(translated)

    for owner, name, original, wrapper in (
            (check.Delegate, 'initStyleOption', original_style, style),
            (check.Check, 'current_item_changed', original_selection, selection)):
        setattr(owner, name, wrapper)
        hooks.append((owner, name, original, wrapper))


class TranslationTool(Tool):
    name = 'traditional-chinese-supplement'
    allowed_in_toolbar = False
    allowed_in_menu = False

    def __init__(self):
        self.translator = TranslationFilter(QApplication.instance())
        self.translator.start(editor=True)
        if self.translator.active:
            translate_editor_checks(self.translator.native_hooks)

    def create_action(self, for_toolbar=True):
        action = QAction(QApplication.instance())
        action.setVisible(False)
        return action
