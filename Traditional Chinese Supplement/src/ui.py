from weakref import WeakSet

from calibre.constants import numeric_version
from qt.core import QApplication, QComboBox, QCheckBox, QEvent, QGroupBox, QLabel, QMenu, QObject, QTimer, QToolTip, QWidget
from calibre.gui2.actions import InterfaceAction
from calibre.gui2.actions.polish import Polish, Report
from calibre_plugins.traditional_chinese_supplement import (
    ai_display, book_display, choice_display, editor_display, kobo_display, library_display, template_display,
)
from calibre_plugins.traditional_chinese_supplement.polish_text import OPTIONS, polish_help, report_hint, translate_report
from calibre.utils.localization import get_lang
from calibre_plugins.traditional_chinese_supplement.display import translate_widget
from calibre_plugins.traditional_chinese_supplement.official import OFFICIAL
from calibre_plugins.traditional_chinese_supplement.catalog_921 import GUI_TEXT
from calibre_plugins.traditional_chinese_supplement.native_text import install_native_text, restore_native_text
from calibre_plugins.traditional_chinese_supplement.preferences import install_toolbar_translation, restore_toolbar_translation
from calibre_plugins.traditional_chinese_supplement.preferences import TEXT
from calibre_plugins.traditional_chinese_supplement.shortcut_translation import install_shortcut_translation, restore_shortcut_translation
import traceback


# Match only known labels, including specific upstream translations.
LABELS = {
    'subset': ('Su&bset all embedded fonts', '精簡所有內嵌字型(&B)'),
    'do_cover': ('Update the co&ver in the book files', '更新書檔中的封面(&V)'),
    'remove_jacket': ('Remove a previously inserted book jac&ket', '移除先前插入的書籍簡介頁(&K)'),
    'compress_images': ('Losslessly compress &images', '無損壓縮圖片(&I)'),
    'download_external_resources': ('&Download external resources', '下載外部資源(&D)'),
    'add_soft_hyphens': ('Add soft &hyphens', '加入軟連字號(&H)'),
    'remove_soft_hyphens': ('Remove soft h&yphens', '移除軟連字號(&Y)'),
    'upgrade_book': ('Up&grade book internals', '升級書籍內部結構(&G)'),
}
HEADINGS = {
    'Subsetting fonts': '精簡內嵌字型',
    'Update cover': '更新封面',
    'Remove book jacket': '移除書籍簡介頁',
    'Losslessly compress images': '無損壓縮圖片',
    'Download external resources': '下載外部資源',
    'Add soft-hyphens': '加入軟連字號',
    'Remove soft-hyphens': '移除軟連字號',
    'Upgrade book': '升級書籍內部結構',
}
DOWNLOAD_HELP = (
    '<p>Download external resources such as images, stylesheets, etc. that point to URLs instead of files in the book.\n'
    'All such resources will be downloaded and added to the book so that the book no longer references any external resources.\n'
    '</p>\n'
)
DOWNLOAD_HELP_ZH = (
    '<p>下載圖片、樣式表等以網址連結的外部資源，並加入書檔，'
    '讓書籍不再依賴這些外部資源。</p>\n'
)


def translate_polish(dialog):
    for name, (english, chinese) in (LABELS | OPTIONS).items():
        checkbox = getattr(dialog, 'opt_' + name, None)
        if isinstance(checkbox, QCheckBox) and checkbox.text().replace('&', '') == english.replace('&', ''):
            checkbox.setText(chinese)
    for name in (*LABELS, *OPTIONS, 'polish'):
        old = dialog.help_text.get(name, '')
        new = polish_help(name, old)
        for english, chinese in HEADINGS.items():
            new = new.replace('<h3>' + english + '</h3>', '<h3>' + chinese + '</h3>')
        if name == 'download_external_resources':
            new = new.replace(DOWNLOAD_HELP, DOWNLOAD_HELP_ZH)
        if new != old:
            dialog.help_text[name] = new
            if dialog.help_label.text() == old:
                dialog.help_label.setText(new)


KFX_TEXT = {
    'Options:': '選項：',
    "Show 'From KFX' completion popup:": '顯示「From KFX」轉換完成通知：',
    'Only on conversion error': '僅在轉換錯誤時',
    'Always': '一律顯示',
    'Never': '永不顯示',
    'Split landscape images when converting comics to PDF': '漫畫轉換為 PDF 時拆分橫向圖片',
    'Desaturate colors when converting Scribe Colorsoft notebooks': '轉換 Scribe Colorsoft 筆記本時降低色彩飽和度',
    "Select whether or not a notification popup will be shown upon completion of a 'From KFX' conversion job.":
        '選擇「From KFX」轉換工作完成後是否顯示通知視窗。',
    'Causes landscape orientation images in comics to be split into separate left and right side images\n'
    'when converting to PDF format. This is intended to break page spreads into individual page\n'
    'images. This option only applies to conversion done using the plugin CLI or From KFX GUI, not\n'
    "conversion using calibre's Convert Books feature.":
        '轉換為 PDF 時，將漫畫的橫向跨頁圖片拆分為左、右兩張單頁圖片。\n'
        '只適用於此外掛的命令列或 From KFX 介面，不適用於 calibre 的「轉換書本」功能。',
    'Mute the colors in Scribe notebooks to better match the files produced by Amazon when exporting them as PDF.':
        '降低 Scribe 筆記本的色彩飽和度，使結果更接近 Amazon 匯出的 PDF。',
}


def is_kfx_config(widget):
    return (isinstance(widget, QWidget) and type(widget).__module__ == 'calibre_plugins.kfx_input.config'
            and type(widget).__name__ == 'ConfigWidget')


def translate_kfx(widget):
    for child in widget.findChildren(QWidget):
        if isinstance(child, (QLabel, QCheckBox)):
            text = child.text()
            if text in KFX_TEXT:
                child.setText(KFX_TEXT[text])
        elif isinstance(child, QGroupBox):
            text = child.title()
            if text in KFX_TEXT:
                child.setTitle(KFX_TEXT[text])
        tip = child.toolTip()
        if tip in KFX_TEXT:
            child.setToolTip(KFX_TEXT[tip])


def translate_window(widget):
    if isinstance(widget, Polish):
        translate_polish(widget)
    elif isinstance(widget, Report):
        translate_report(widget)
    elif is_kfx_config(widget):
        translate_kfx(widget)
    else:
        translate_widget(widget)


def translate_native_actions(gui):
    for owner in tuple(getattr(gui, 'iactions', {}).values()):
        if type(owner).__module__.startswith('calibre.gui2.actions.'):
            action = getattr(owner, 'qaction', None)
            if action is not None:
                text = action.text()
                translated = OFFICIAL.get(text, GUI_TEXT.get(text))
                if translated:
                    action.setText(translated)


def translate_library_actions(gui):
    for name, module in (
        ('Open Folder', 'calibre.gui2.actions.open'),
        ('Show Book Details', 'calibre.gui2.actions.show_book_details'),
    ):
        owner = getattr(gui, 'iactions', {}).get(name)
        if owner is None or type(owner).__module__ != module:
            continue
        actions = [owner.qaction]
        menu = owner.qaction.menu()
        if menu is not None:
            actions.extend(menu.actions())
        for action in actions:
            text = action.text()
            translated = TEXT.get(text, OFFICIAL.get(text, GUI_TEXT.get(text, text)))
            if translated != text:
                action.setText(translated)


class TranslationFilter(QObject):
    def start(self, *, editor=False):
        self.is_921 = numeric_version == (9, 21, 0)
        self.display_921 = not editor and self.is_921
        self.delegates = WeakSet()
        self.failures = set()
        self.pending_windows = set()
        self.refresh_timer = QTimer(self)
        self.refresh_timer.setSingleShot(True)
        self.refresh_timer.timeout.connect(self.refresh_shown_windows)
        self.active = get_lang().lower().replace('-', '_') in ('zh_tw', 'zh_hant', 'zh_hant_tw')
        if self.active:
            self.native_hooks = install_native_text(editor=editor)
            translate_native_actions(self.parent())
            translate_library_actions(self.parent())
            self.original_toolbar_data = install_toolbar_translation()
            self.original_shortcuts = install_shortcut_translation(GUI_TEXT | OFFICIAL | TEXT)
            app = QApplication.instance()
            app.installEventFilter(self)
            for widget in app.allWidgets():
                self.translate_safely(widget)

    def draw_combo(self, widget, choices, delegate=choice_display.DisplayDelegate):
        if widget is None or (isinstance(widget, QComboBox) and widget.isEditable()):
            return
        # 第三方自訂的繪製方式和編輯行為不可被覆蓋。
        original = widget.itemDelegate()
        if original is None or original.metaObject().className() not in (
                'QStyledItemDelegate', 'QComboMenuDelegate', 'QComboBoxDelegate'):
            return
        self.delegates.add(delegate(widget, choices))

    def translate_safely(self, widget):
        try:
            translate_window(widget)
            if self.is_921:
                editor_display.translate_widget(widget, self.draw_combo)
            if self.display_921:
                choice_display.translate_widget(widget, self.draw_combo)
                ai_display.translate_widget(widget, self.draw_combo, self.native_hooks)
                book_display.translate_widget(widget, self.draw_combo)
                template_display.translate_widget(widget, self.draw_combo)
                kobo_display.translate_widget(widget, self.draw_combo)
                library_display.translate_widget(widget, self.draw_combo)
        except Exception as error:
            failure = (type(widget).__name__, type(error).__name__)
            if failure not in self.failures:
                self.failures.add(failure)
                print('正體中文補強：略過無法處理的元件', failure)
                traceback.print_exc()

    def stop(self):
        if getattr(self, 'active', False):
            for delegate in tuple(self.delegates):
                try:
                    delegate.restore()
                except RuntimeError:
                    pass  # 所屬視窗已由 Qt 釋放。
            self.delegates.clear()
            restore_native_text(self.native_hooks)
            restore_toolbar_translation(self.original_toolbar_data)
            restore_shortcut_translation(self.original_shortcuts)
        self.active = False
        if hasattr(self, 'refresh_timer'):
            self.refresh_timer.stop()
            self.pending_windows.clear()
        app = QApplication.instance()
        if app is not None:
            app.removeEventFilter(self)

    def tooltip(self, watched, event):
        hint = editor_display.hint(watched, event)
        if hint or not self.display_921:
            return hint
        view = watched.parentWidget()
        panel = view.parentWidget() if view is not None else None
        if isinstance(panel, Report) and view is getattr(panel, 'view', None) and watched is view.viewport():
            return report_hint(view, event.pos())
        return (choice_display.search_hint(watched) or book_display.hint(watched, event)
                or template_display.hint(watched, event) or ai_display.hint(watched, event))

    def eventFilter(self, watched, event):
        if self.active and self.is_921 and event.type() == QEvent.Type.ToolTip and isinstance(watched, QWidget):
            try:
                hint = self.tooltip(watched, event)
            except (AttributeError, RuntimeError):
                # 視窗建立或關閉途中，交回 Qt 處理原有提示。
                return False
            if hint:
                QToolTip.showText(event.globalPos(), hint, watched)
                return True
        if self.active and event.type() in (QEvent.Type.Show, QEvent.Type.LayoutRequest):
            if isinstance(watched, QMenu) and event.type() == QEvent.Type.Show:
                translate_library_actions(self.parent())
            self.translate_safely(watched)
            if isinstance(watched, QWidget) and type(watched).__module__.startswith(('calibre.gui2.preferences', 'calibre.gui2.convert')):
                self.pending_windows.add(watched.window())
                self.refresh_timer.start(0)
        return False

    def refresh_shown_windows(self):
        pending, self.pending_windows = self.pending_windows, set()
        if not self.active:
            return
        for window in pending:
            try:
                widgets = [window, *window.findChildren(QWidget)]
            except RuntimeError:
                continue
            for widget in widgets:
                self.translate_safely(widget)


class TranslationAction(InterfaceAction):
    name = 'Traditional Chinese Supplement'
    action_spec = ('正體中文補強', None, '補齊已支援視窗的正體中文顯示文字', None)
    action_type = 'global'
    dont_add_to = frozenset(('toolbar', 'toolbar-device', 'toolbar-child', 'menubar',
                             'menubar-device', 'context-menu', 'context-menu-device',
                             'context-menu-split', 'context-menu-cover-browser', 'searchbar'))

    def genesis(self):
        self.qaction.setVisible(False)
        self.translator = None

    def initialization_complete(self):
        self.translator = TranslationFilter(self.gui)
        self.translator.start()

    def shutting_down(self):
        if self.translator is not None:
            self.translator.stop()
        return True
