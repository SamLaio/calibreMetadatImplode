import os
import re
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import ROOT
from calibre.constants import numeric_version
from calibre.db.search import DateSearch
from calibre.srv import code
from calibre.utils import localization
from calibre.utils.ffml_processor import FFMLProcessor
from calibre.utils.formatter_functions import formatter_functions
from calibre.utils.ipc.launch import Worker
from calibre.utils.ipc.simple_worker import fork_job
from calibre_plugins.traditional_chinese_supplement import process_text, shared_921
from calibre_plugins.traditional_chinese_supplement.native_text import install_native_text, restore_native_text


@unittest.skipUnless(numeric_version == (9, 21, 0), '使用 calibre 9.21.0 的主訊息目錄')
class ProcessTextTests(unittest.TestCase):
    def setUp(self):
        cache = TemporaryDirectory(dir=ROOT / 'dist')
        self.addCleanup(cache.cleanup)
        self.enterContext(patch.object(process_text, 'cache_dir', return_value=cache.name))
        self.enterContext(patch.dict(os.environ, CALIBRE_OVERRIDE_LANG='zh_TW'))
        os.environ.pop(process_text.TRANSLATION_ENV, None)

    def test_catalog_preserves_official_messages_and_plural_forms(self):
        path = process_text.translation_path()
        catalog = localization.Translator(localization.load_po(path))
        self.assertEqual(len(shared_921.VIEWER_TEXT) + len(shared_921.VIEWER_PLURALS), 82)
        for source, target in shared_921.VIEWER_TEXT.items():
            self.assertEqual(catalog.gettext(source), target, source)
        # 內建 AI 動作名稱會決定停用動作的儲存順序。
        for key in ('lastmonth', 'thisyear', 'lastyear', 'monthsago', 'yearsago', '[Image: {}]', 'username',
                    'Define', 'Key points', 'Fix grammar', 'Translate'):
            self.assertEqual(catalog.gettext(key), localization._(key))
        for key, (plural, one, many) in shared_921.VIEWER_PLURALS.items():
            for n in (0, 1, 2):
                self.assertEqual(catalog.ngettext(key, plural, n), one if n == 1 else many, key)
        for n in (0, 1, 2):
            self.assertEqual(catalog.ngettext('1 day', '{} days', n), localization.ngettext('1 day', '{} days', n))
        self.assertEqual(catalog.gettext('Cancel'), localization._('Cancel'))

    def test_real_worker_and_restoration(self):
        def search_terms():
            search = DateSearch()
            return (search.local_lastmonth, search.local_thisyear, search.local_lastyear,
                    [(pat.pattern, term) for pat, term in search.ago_pats])

        terms = search_terms()
        before = Worker.env, localization._, code.BROWSE_FIELD_DESCRIPTIONS
        hooks = install_native_text()
        try:
            key = process_text.TRANSLATION_ENV
            self.assertNotIn(key, os.environ)
            for worker in (Worker(), Worker(job_name='ebook-viewer'), Worker(gui=True, job_name='ebook-edit'),
                           Worker({'CALIBRE_OVERRIDE_LANG': 'en'}, gui=True, job_name='ebook-viewer')):
                self.assertNotIn(key, worker.env)
            self.assertEqual(Worker({key: 'custom.po'}, gui=True, job_name='ebook-viewer').env[key], 'custom.po')
            self.assertIn(key, Worker(gui=True, job_name='ebook-viewer').env)
            self.assertEqual(localization._('Entire book'), 'Entire book')
            self.assertEqual(code.BROWSE_FIELD_DESCRIPTIONS['authors'], '瀏覽所有作者')
            job = fork_job('calibre.utils.localization', '_', ('Entire book',), timeout=30, no_output=True)
            self.assertEqual(job['result'], 'Entire book')
            self.assertEqual(terms, search_terms())
            self.assertEqual(eval('_("[Image: {}]")', {'__name__': 'calibre.ebooks.txt.txtml'}), '[Image: {}]')
        finally:
            restore_native_text(hooks)
        self.assertEqual(before, (Worker.env, localization._, code.BROWSE_FIELD_DESCRIPTIONS))
        self.assertNotIn(process_text.TRANSLATION_ENV, Worker().env)

    def test_viewer_display_preserves_print_settings_and_actions(self):
        from calibre.gui2 import Application
        from calibre.gui2.viewer import printing, toolbars, ui
        from qt.core import QApplication, QMenu, QObject, pyqtSignal

        app = QApplication.instance() or Application([])
        catalog = localization.Translator(localization.load_po(process_text.translation_path()))

        def print_settings(translate):
            with patch.object(printing, '_', translate), patch.object(printing, 'vprefs', {}):
                dialog = printing.PrintDialog('Test')
                labels, settings = [], []
                for i in range(dialog.margin_unit.count()):
                    dialog.margin_unit.setCurrentIndex(i)
                    dialog.left_margin.setValue((i + 1) * 0.6)
                    dialog.save_used_values()
                    labels.append((dialog.margin_unit.currentText(), dialog.left_margin.suffix().strip()))
                    settings.append((dialog.margin_unit.currentData(), dialog.data, dict(printing.vprefs)))
                dialog.close()
                return labels, settings

        _, original = print_settings(printing._)
        labels, translated = print_settings(catalog.gettext)
        self.assertEqual(translated, original)
        self.assertEqual([s[0] for s in translated], ['inch', 'centimeter', 'millimeter', 'point'])
        self.assertEqual([label for label, suffix in labels], ['英吋', '公分', '公釐', '點'])
        self.assertEqual([suffix for label, suffix in labels[1:3]], ['公分', '公釐'])

        class Window(QObject):
            resize_window_requested = pyqtSignal(int, int)
            window_size_switch_triggered = toolbars.ActionsToolBar.window_size_switch_triggered
            window_size_delete_triggered = toolbars.ActionsToolBar.window_size_delete_triggered
            save_current_window_size = Mock()

        window = Window(app)
        window.window_size_menu = QMenu()
        resize = Mock()
        window.resize_window_requested.connect(resize)
        with patch.object(toolbars, '_', catalog.gettext), patch.object(
                toolbars, 'saved_window_sizes', return_value={'A & B:5': (732, 542)}):
            toolbars.ActionsToolBar.populate_window_size_menu(window)
        action = window.window_size_menu.actions()[0]
        self.assertEqual(action.text(), 'A && B:5（732 × 542）')
        self.assertEqual(action.objectName(), 'window-size-switch-action:A & B:5')
        action.trigger()
        resize.assert_called_once_with(732, 542)

        viewer = Mock()
        viewer.check_for_read_aloud = lambda where: ui.EbookViewer.check_for_read_aloud(viewer, where)
        active = viewer.actions_toolbar.toggle_read_aloud_action.isChecked
        with patch.object(ui, '_', catalog.gettext), patch.object(ui, 'error_dialog') as error:
            active.return_value = True
            ui.EbookViewer.bookmark_activated(viewer, 'test-cfi')
            self.assertIn('書籤', error.call_args.args[2])
            viewer.goto_cfi.assert_not_called()
            active.return_value = False
            ui.EbookViewer.bookmark_activated(viewer, 'test-cfi')
            viewer.goto_cfi.assert_called_once_with('test-cfi', add_to_history=True)

    def test_viewer_action_glossary_preserves_labels_order_and_prompts(self):
        from calibre.gui2 import Application
        from calibre.gui2.viewer import llm
        from qt.core import QApplication, Qt

        self.app = QApplication.instance() or Application([])
        catalog = localization.Translator(localization.load_po(process_text.translation_path()))
        self.addCleanup(llm.default_actions.cache_clear)

        def snapshot(translate):
            with patch.object(llm, '_', translate):
                llm.default_actions.cache_clear()
                settings = llm.LLMSettingsWidget()
                items = settings.actions_list
                labels = [(items.item(i).data(Qt.ItemDataRole.UserRole).name, items.item(i).text())
                          for i in range(items.count())]
                panel = llm.LLMPanel()
                panel.latched_conversation_text = 'Define'
                with patch.object(panel, 'start_api_call') as send:
                    for action in llm.current_actions():
                        panel.activate_action(action)
                message = panel.choose_action_message()
                ids = re.findall(r'http://[^/]+/([0-9a-f]+)"', message)
                self.assertEqual(len(ids), send.call_count)
                return (labels, send.call_args_list, ids), message

        before, _ = snapshot(llm._)
        after, message = snapshot(catalog.gettext)
        self.assertEqual(before, after)
        for text in ('Define（解釋詞義）', 'Key points（摘要重點）', 'Fix grammar（修正文法）', 'Translate（翻譯）',
                     '<i>Define</i>', '{selected}'):
            self.assertIn(text, message)

    def test_template_documentation(self):
        hooks = install_native_text()
        try:
            processor = FFMLProcessor()
            seen = set()
            for name, function in formatter_functions().get_builtins().items():
                doc = function.doc
                if getattr(doc, 'msgid', None) in shared_921.FUNCTION_HELP:
                    seen.add(doc.msgid)
                    processor.document_to_html(doc, name, safe=False)
                    processor.document_to_rst(doc, name, safe=False)
            self.assertEqual(len(seen), 127)
            self.assertIn('依字典順序比較', formatter_functions().get_builtins()['strcmp'].doc)
        finally:
            restore_native_text(hooks)


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ProcessTextTests))
    raise SystemExit(not result.wasSuccessful())
