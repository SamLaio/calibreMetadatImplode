import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import TranslationTests, ROOT, plugin, ui
from calibre_plugins.traditional_chinese_supplement import display
from calibre_plugins.traditional_chinese_supplement.strings import COMMON, SCOPES
from qt.core import (QAction, QApplication, QCheckBox, QComboBox, QEvent, QGroupBox,
                     QLabel, QLineEdit, QMainWindow, QSpinBox, QTableWidget, QWidget)


class DisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        TranslationTests.setUpClass()
        cls.app = TranslationTests.app

    def setUp(self):
        self.windows = []

    def tearDown(self):
        for widget in self.windows:
            widget.close()
            widget.deleteLater()
        self.app.processEvents()

    def root(self, scope):
        module = scope if scope.startswith('calibre.') else 'calibre_plugins.' + scope + '.config'
        cls = type('ConfigWidget', (QWidget,), {'__module__': module})
        widget = cls()
        self.windows.append(widget)
        return widget

    def test_every_dictionary_entry_is_scoped_and_idempotent(self):
        for scope, texts in SCOPES.items():
            root = self.root(scope)
            for source, target in {**COMMON, **texts}.items():
                with self.subTest(scope=scope, source=source):
                    label = QCheckBox(source, root)
                    display.translate_widget(label)
                    self.assertEqual(label.text(), target)
                    display.translate_widget(label)
                    self.assertEqual(label.text(), target)
                    label.deleteLater()

    def test_metadata_field_labels_are_never_translated(self):
        for scope in ('calibre.gui2.metadata.single', 'calibre.gui2.dialogs.metadata_bulk'):
            root = self.root(scope)
            for source in ('Data files', 'Clear the rules', '書本詳細資料', 'Rating', 'Status', 'Review'):
                label, group = QLabel(source, root), QGroupBox(source, root)
                display.translate_widget(label)
                display.translate_widget(group)
                self.assertEqual((label.text(), group.title()), (source, source))

    def test_native_messages_and_scope(self):
        from calibre_plugins.traditional_chinese_supplement.native_text import native_gettext
        gui = {'__name__': 'calibre.gui2.dialogs.test'}
        for source, translated, expected in (
            ('Apply', '儲存', '套用'),
            ('Save', '儲存', '儲存'),
            ('Test author mapping rules', '編輯作者對應規則', '測試作者對應規則'),
            ('Vacuum', '清空全文搜尋資料庫。這可能非常緩慢且佔用大量記憶體，具體取決於資料庫的大小。', '重整全文搜尋資料庫'),
            ('Save to disk', '您正在將檔案儲存到 calibre 書庫中。這可能會使書庫損毀。「存至硬碟中」的意思是將檔案匯出至calibre書庫的任何地方', '書庫以外的位置'),
        ):
            gui['_'] = translate = native_gettext(lambda text: translated)
            self.assertIn(expected, eval('_(' + repr(source) + ')', gui))
            self.assertEqual(translate(source), translated)

    def test_921_missing_translations_respect_context_and_scope(self):
        from calibre_plugins.traditional_chinese_supplement.native_text import native_gettext, native_pgettext
        pg = native_pgettext(lambda context, text: text)
        gui = {'__name__': 'calibre.gui2.library.annotations', 'pg': pg}
        for context, target in (
            ('mark books matching search result instead of filtering them', '醒目標示'),
            ('type of annotation', '劃記'),
            ('unknown', 'Highlight'),
        ):
            gui['context'] = context
            self.assertEqual(eval('pg(context, "Highlight")', gui), target)
            self.assertEqual(pg(context, 'Highlight'), 'Highlight')
        gui['context'] = 'book store in the Get books calibre feature'
        gui['pg'] = native_pgettext(lambda context, text: '儲存')
        self.assertEqual(eval('pg(context, "Store")', gui), '書店')
        gui['pg'] = native_pgettext(lambda context, text: '線上書店')
        self.assertEqual(eval('pg(context, "Store")', gui), '線上書店')
        gui['tr'] = native_gettext(lambda one, many, n: one if n == 1 else many)
        gui.update(one='One book deleted from library.', many='{} books deleted from library.')
        self.assertEqual(eval('tr(one, many, 1)', gui), '已從書庫刪除 1 本書。')
        self.assertEqual(eval('tr(one, many, 3).format(3)', gui), '已從書庫刪除 3 本書。')
        gui['tr'] = native_gettext(lambda text: '官方新譯')
        self.assertEqual(eval('tr(one)', gui), '官方新譯')

    def test_official_translations_are_exact_and_stable(self):
        from calibre_plugins.traditional_chinese_supplement.official import OFFICIAL
        label = QLabel(self.root('calibre.gui2.preferences'))
        for source, target in OFFICIAL.items():
            with self.subTest(source=source):
                label.setText(source)
                display.translate_widget(label)
                self.assertEqual(label.text(), target)
                display.translate_widget(label)
                self.assertEqual(label.text(), target)
        for text in ('我的書本詳細資料', '自訂字體名稱'):
            label.setText(text)
            display.translate_widget(label)
            self.assertEqual(label.text(), text)
        other = QLabel('書本詳細資料', self.root('dedrm'))
        display.translate_widget(other)
        self.assertEqual(other.text(), '書本詳細資料')

    def test_official_server_labels_preserve_values(self):
        root = self.root('calibre.gui2.preferences.server')
        label = QLabel('最大进程数:', root)
        combo = QComboBox(root)
        combo.addItem('cover_grid', 'cover_grid')
        edit = QLineEdit('最大进程数', root)
        spin = QSpinBox(root)
        spin.setValue(60)
        for widget in (label, combo, edit, spin):
            display.translate_widget(widget)
        self.assertEqual(label.text(), '程序數上限：')
        self.assertEqual(combo.currentData(), 'cover_grid')
        self.assertEqual(combo.currentText(), 'cover_grid')
        self.assertEqual(edit.text(), '最大进程数')
        self.assertEqual(spin.value(), 60)
        self.assertEqual(display.scope_for(self.root('unrelated')), None)

    def test_real_editor_accessibility_and_existing_actions(self):
        import builtins
        from collections import Counter
        from string import Formatter
        from calibre.gui2.tweak_book import accessibility
        from calibre.utils import localization
        from calibre_plugins.traditional_chinese_supplement.editor_strings import EDITOR_SCOPE, EDITOR_TEXT
        from calibre_plugins.traditional_chinese_supplement.main import TranslationTool

        root = type('EditorWindow', (QMainWindow,), {'__module__': EDITOR_SCOPE})(None)
        self.windows.append(root)
        action = QAction('Close tabs to the &right', root)
        action.setData('close-right')
        with (patch.object(builtins, '_', new=lambda text: text),
              patch.object(localization, '_', new=accessibility._),
              patch.object(builtins, 'ngettext', new=builtins.ngettext),
              patch.object(localization, 'ngettext', new=accessibility.ngettext),
              patch.object(accessibility, 'ngettext', new=accessibility.ngettext),
              patch.object(accessibility, '_', new=accessibility._),
              patch.object(ui, 'get_lang', return_value='zh_TW')):
            tool = TranslationTool()
            try:
                panel = accessibility.CheckList('Accessibility', accessibility.ACCESS_MODE,
                                                ('tactile',), ['tactile'], parent=root)
                self.assertEqual(panel.boxes['tactile'].text(), '觸覺內容，例如點字')
                self.assertEqual(panel.values, ['tactile'])
                editor = vars(accessibility).copy()
                self.assertEqual(eval("ngettext('One image', '{} images', 2).format(2)", editor), '2 張圖片')
                self.assertEqual(builtins._('Accessibility'), 'Accessibility')
                root.show()
                self.app.processEvents()
                self.assertEqual(action.text(), '關閉右側分頁(&R)')
                self.assertEqual(action.data(), 'close-right')
            finally:
                tool.translator.stop()

        fields = lambda text: Counter((name, spec, conversion) for _, name, spec, conversion
                                      in Formatter().parse(text) if name is not None)
        for source, target in EDITOR_TEXT.items():
            self.assertEqual(fields(source), fields(target), source)
            self.assertEqual(source.count('%s'), target.count('%s'), source)

    def test_save_template_translates_help_without_changing_template(self):
        from calibre.gui2.preferences.save_template import SaveTemplate
        from calibre.library.save_to_disk import config

        panel = SaveTemplate()
        self.windows.append(panel)
        template = '{series}/[{id}]{title} - {authors}'
        tooltip = config().get_option('template').help
        panel.initialize('save_to_disk', template, tooltip, None)
        # Exercise the fallback even if a future official locale supplies these translations.
        panel.help_label.setText('<b>Title and series</b> will have articles moved to the end '
                                 'unless you change the tweak "save_template_title_series_sorting"')
        panel.template_variables.setHtml('<table><tr><td>pages</td>'
                                         '<td>The calibre internal page count</td></tr></table>')
        self.assertIn("\n", panel.opt_template.toolTip())
        display.translate_widget(panel)
        self.assertIn('冠詞', panel.help_label.text())
        self.assertIn('save_template_title_series_sorting', panel.help_label.text())
        self.assertIn('pages', panel.template_variables.toPlainText())
        self.assertIn('calibre 內建頁數統計', panel.template_variables.toPlainText())
        for text in (panel.opt_template.toolTip(), panel.opt_template.statusTip(), panel.opt_template.whatsThis()):
            self.assertIn('預設範本', text)
            self.assertIn('可用欄位', text)
            self.assertNotIn('Available controls', text)
        self.assertIn('{author_sort}/{title}/{title} - {authors}', panel.opt_template.toolTip())
        self.assertEqual(panel.opt_template.text(), template)

    def test_semantic_values_and_business_signals_are_unchanged(self):
        root = self.root('goodreads')
        combo = QComboBox(root)
        combo.addItem('Add genre mapping', 'internal-id')
        combo.addItem('Options:', 'other-id')
        combo.setCurrentIndex(1)
        combo_changed = Mock()
        combo.currentIndexChanged.connect(combo_changed)
        edit = QLineEdit('Add genre mapping', root)
        changed = Mock()
        edit.textChanged.connect(changed)
        check = QCheckBox('Use first published date', root)
        check.setChecked(True)
        toggled = Mock()
        clicked = Mock()
        check.toggled.connect(toggled)
        check.clicked.connect(clicked)
        spin = QSpinBox(root)
        spin.setValue(37)
        action = QAction('Add genre mapping', root)
        action.setData('untranslated-action-key')
        for widget in root.findChildren(QWidget):
            display.translate_widget(widget)
        self.assertEqual(combo.currentIndex(), 1)
        self.assertEqual([combo.itemText(i) for i in range(2)], ['Add genre mapping', 'Options:'])
        self.assertEqual([combo.itemData(i) for i in range(2)], ['internal-id', 'other-id'])
        self.assertEqual(edit.text(), 'Add genre mapping')
        self.assertEqual(spin.value(), 37)
        self.assertTrue(check.isChecked())
        self.assertEqual(action.data(), 'untranslated-action-key')
        combo_changed.assert_not_called()
        changed.assert_not_called()
        toggled.assert_not_called()
        clicked.assert_not_called()
        check.click()
        clicked.assert_called_once()
        self.assertFalse(check.isChecked())

    def test_table_cells_unknown_and_other_plugins_are_untouched(self):
        root = self.root('goodreads')
        table = QTableWidget(1, 1, root)
        label = QLabel('Add genre mapping')
        table.setCellWidget(0, 0, label)
        display.translate_widget(label)
        self.assertEqual(label.text(), 'Add genre mapping')
        other = self.root('unrelated')
        unknown = QLabel('Add genre mapping', other)
        display.translate_widget(unknown)
        self.assertEqual(unknown.text(), 'Add genre mapping')
        chinese = QLabel('既有中文', root)
        display.translate_widget(chinese)
        self.assertEqual(chinese.text(), '既有中文')

    def test_group_title_tooltip_and_layout_change(self):
        root = self.root('goodreads')
        group = QGroupBox('Options:', root)
        label = QLabel('Get ASIN for kindle editions', group)
        label.setToolTip('Add genre mapping')
        display.translate_widget(group)
        display.translate_widget(label)
        self.assertEqual(group.title(), '選項：')
        self.assertIn('ASIN', label.text())
        self.assertEqual(label.toolTip(), '新增類型對應')

    def test_filter_catches_failure_instead_of_escaping_qt(self):
        root = self.root('goodreads')
        translator = ui.TranslationFilter()
        with patch.object(ui, 'get_lang', return_value='zh_TW'):
            translator.start()
        try:
            with patch.object(ui, 'translate_window', side_effect=RuntimeError('test failure')), patch.object(ui.traceback, 'print_exc') as log:
                QApplication.sendEvent(root, QEvent(QEvent.Type.Show))
                log.assert_called_once()
            self.assertIn(('ConfigWidget', 'RuntimeError'), translator.failures)
        finally:
            translator.stop()

    def test_real_metadata_window_and_library_remain_unchanged(self):
        import tempfile
        from contextlib import closing
        from io import BytesIO
        from calibre.db.legacy import LibraryDatabase
        from calibre.ebooks.metadata.book.base import Metadata
        from calibre.gui2.dialogs.data_files_manager import DataFilesManager
        from calibre.gui2.metadata.basic_widgets import AuthorSortEdit
        from calibre.gui2.metadata.single import MetadataSingleDialog
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=ROOT / 'dist'))
        with closing(LibraryDatabase(folder)) as db:
            db.new_api.create_custom_column('test', 'Data files', 'comments', False)
        with closing(LibraryDatabase(folder)) as db:
            def columns():
                return list(db.new_api.backend.execute('SELECT * FROM custom_columns ORDER BY id'))
            schema_before = columns()
            titles = ('Data files', '1 Data &files', '2 Data files')
            ids = [db.create_book_entry(Metadata(title, ['Test Author'])) for title in titles]
            for count, book_id in enumerate(ids[1:], 1):
                db.new_api.add_extra_files(book_id, {f'data/{i}.txt': BytesIO(b'test') for i in range(count)})
            db.new_api.set_field('#test', {ids[0]: 'No Hardcover identifier'})
            original = AuthorSortEdit.TOOLTIP
            translator = ui.TranslationFilter()
            with patch.object(ui, 'get_lang', return_value='zh_TW'):
                translator.start()
            try:
                dialog = MetadataSingleDialog(db, editing_multiple=True)
                self.windows.append(dialog)
                dialog.set_current_callback = None
                dialog.id_list, dialog.current_row = ids, 0
                button = dialog.data_files_button
                icon = button.icon().cacheKey()
                self.assertFalse(button.icon().isNull())
                for delta, count in ((0, 0), (1, 1), (1, 2), (-1, 1)):
                    dialog.do_one(delta=delta, apply_changes=False)
                    dialog.show()
                    self.app.processEvents()
                    self.assertEqual(button.text(), f'{count} 個資料檔案(&F)')
                    self.assertEqual(button.icon().cacheKey(), icon)
                    self.assertEqual(button.shortcut().toString(), 'Alt+F')
                    self.assertEqual(dialog.title.current_val, titles[count])
                self.assertIn('管理這本書的附加資料檔案', button.toolTip())
                self.assertIn('指定這本書的作者排序方式', dialog.author_sort.toolTip())
                self.assertEqual(dialog.cover.download_cover_button.text(), '下載(&D)')
                self.assertEqual(dialog.cover.generate_cover_button.text(), '產生(&G)')
                if hasattr(dialog.cover, 'ai_generate_cover_button'):
                    self.assertEqual(dialog.cover.ai_generate_cover_button.text(), 'AI 產生(&A)')
                opened = []
                with patch.object(DataFilesManager, 'exec', lambda manager: opened.append(manager.book_id)):
                    button.click()
                self.assertEqual(opened, [ids[1]])
                self.assertEqual(button.text(), '1 個資料檔案(&F)')
                self.assertEqual(tuple(db.new_api.field_for('title', i) for i in ids), titles)
                self.assertFalse(translator.failures)
            finally:
                translator.stop()
            self.assertEqual(AuthorSortEdit.TOOLTIP, original)
            self.assertEqual(columns(), schema_before)
            self.assertEqual(db.new_api.field_for('#test', ids[0]), 'No Hardcover identifier')

    def test_main_action_is_hidden_but_translation_starts(self):
        gui = QMainWindow()
        self.windows.append(gui)
        action = ui.TranslationAction(gui, None)
        action.qaction = QAction('正體中文補強', gui)
        action.genesis()
        self.assertFalse(action.qaction.isVisible())
        self.assertIn('toolbar', action.dont_add_to)
        with patch.object(ui, 'get_lang', return_value='zh_TW'):
            action.initialization_complete()
        self.assertTrue(action.translator.active)
        action.shutting_down()

    def test_same_archive_supports_main_gui_and_editor(self):
        from calibre.customize import EditBookToolPlugin, InterfaceActionBase
        from calibre.gui2.tweak_book import plugin as editor_plugin
        self.assertTrue(issubclass(type(plugin.TraditionalChineseSupplement(None)), InterfaceActionBase))
        self.assertTrue(issubclass(plugin.TraditionalChineseSupplement, EditBookToolPlugin))
        base = plugin.TraditionalChineseSupplement(None)
        tools = list(editor_plugin.load_plugin_tools(base))
        self.assertEqual(len(tools), 1)
        self.assertFalse(tools[0].allowed_in_toolbar)
        self.assertFalse(tools[0].allowed_in_menu)
        self.assertTrue(tools[0].translator.active)
        gui = QMainWindow()
        self.windows.append(gui)
        tool = tools[0]
        with patch.object(editor_plugin, 'get_boss', return_value=SimpleNamespace(gui=gui)), patch.object(ui, 'get_lang', return_value='zh_TW'):
            first = tool.create_action(True)
            translator = tool.translator
            second = tool.create_action(False)
            self.assertIs(tool.translator, translator)
            self.assertTrue(translator.active)
            self.assertFalse(first.isVisible())
            self.assertFalse(second.isVisible())
            translator.stop()


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(DisplayTests))
    raise SystemExit(not result.wasSuccessful())
