import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import config_dir, ui
from calibre.constants import numeric_version
from calibre.ebooks.oeb.polish.tts import embed_tts
from calibre.gui2 import Application, error_dialog
from calibre.gui2.dialogs.template_dialog import DocViewer
from calibre.gui2.tts import download
from calibre.gui2.tweak_book import grammar, tts
from calibre.utils.ffml_processor import FFMLProcessor
from calibre.utils.formatter_functions import TranslatedStringWithRaw
from calibre.utils.grammar import checker, models
from calibre.utils.localization import _
from qt.core import QEvent, QHelpEvent, QMainWindow, QStyleOptionViewItem, QToolTip, QWidget


@unittest.skipUnless(numeric_version == (9, 21, 0), '僅適用於 calibre 9.21.0')
class EditorDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Application.instance() or Application([])

    def setUp(self):
        self.root = QMainWindow()
        self.addCleanup(self.root.close)
        self.tr = ui.TranslationFilter()
        self.addCleanup(self.tr.stop)
        self.enterContext(patch.object(ui, 'get_lang', return_value='zh_TW'))

    def tearDown(self):
        self.assertFalse(self.tr.failures)

    def tooltip(self, widget, pos=None):
        pos = pos or widget.rect().center()
        with patch.object(QToolTip, 'showText') as show:
            self.app.sendEvent(widget, QHelpEvent(QEvent.Type.ToolTip, pos, widget.mapToGlobal(pos)))
            return show.call_args.args[1] if show.called else None

    def check_error(self, call, translation):
        box = error_dialog(*call.args, det_msg=call.kwargs['det_msg'], show=False)
        box.show()
        self.app.processEvents()
        before = box.windowTitle(), box.msg.text(), box.det_msg.toPlainText()
        self.assertEqual(self.tooltip(box.msg), translation)
        self.assertEqual(before[1:], (call.args[2], call.kwargs['det_msg']))
        self.assertEqual(before, (box.windowTitle(), box.msg.text(), box.det_msg.toPlainText()))
        other = error_dialog(self.root, *call.args[1:], det_msg=call.kwargs['det_msg'], show=False)
        self.assertIsNone(self.tooltip(other.msg))
        box.close()
        other.close()

    def test_narration(self):
        self.tr.start(editor=True)
        with patch.object(tts, 'EngineSettingsWidget', QWidget):
            dialog = tts.TTSEmbed(SimpleNamespace(book_type='azw3'), self.root)
        with patch.object(tts, 'error_dialog') as error:
            dialog.worker()
            self.app.processEvents()
            self.check_error(error.call_args, '只有 EPUB 格式支援嵌入與文字同步的朗讀音訊')
        progress = tts.Progress()
        self.addCleanup(progress.close)
        progress.show()
        progress.cancel_requested = True
        self.assertFalse(embed_tts(SimpleNamespace(book_type='epub', opf_version_parsed=(2, 0)), progress))
        self.app.processEvents()
        self.assertEqual(progress.current_stage, 'Updating book internals')
        self.assertEqual(progress.stage_label.text(), '<b>正在更新書籍內部結構')
        progress.cancel_requested = False
        stage = _('Converting text to speech')
        for count in (1, 3, 8):
            self.assertFalse(progress(stage, f'Sentence: {count} of 8', count, 8))
            self.app.processEvents()
            self.assertEqual((progress.current_stage, progress.bar.value(), progress.bar.maximum()), (stage, count, 8))
            self.assertEqual(progress.detail_label.text(), f'句子：第 {count} 句，共 8 句')
        for other, count in (('Processing HTML', 2), (stage, 4)):
            progress(other, 'Sentence: 2 of 8', count, 8)
            self.app.processEvents()
            self.assertEqual(progress.detail_label.text(), 'Sentence: 2 of 8')
        self.tr.stop()
        progress(stage, 'Sentence: 2 of 8', 2, 8)
        self.app.processEvents()
        self.assertEqual(progress.detail_label.text(), 'Sentence: 2 of 8')

    def test_other_locales_and_versions(self):
        progress = tts.Progress()
        self.addCleanup(progress.close)
        progress.show()
        for lang, version in (('en', numeric_version), ('zh_TW', (9, 20, 0))):
            with patch.object(ui, 'get_lang', return_value=lang), patch.object(ui, 'numeric_version', version):
                self.tr.start(editor=True)
                progress('Updating book internals', '', 0, 1)
                self.app.processEvents()
                self.assertEqual(progress.stage_label.text(), '<b>Updating book internals')
                self.tr.stop()

    def test_grammar_errors(self):
        self.tr.start(editor=True)
        panel = grammar.GrammarCheck(self.root)
        for error, translation in (
                ('The grammar checking worker process crashed', '文法檢查背景程序異常終止'),
                ('Failed to start the grammar checking worker process', '無法啟動文法檢查背景程序')):
            panel.errors = [(error, 'TEST')]
            with patch.object(grammar, 'error_dialog') as spy:
                panel.report_errors()
            self.assertEqual(panel.errors, [])
            self.check_error(spy.call_args, translation)
        suggestions = grammar.RewriteSuggestionsPanel(self.root).suggestions
        suggestions.error = 'Failed to start the grammar suggestions worker process'
        suggestions.update_status()
        before = suggestions.error, suggestions.status.text()
        self.assertEqual(self.tooltip(suggestions.status), '無法啟動文法建議背景程序')
        self.assertEqual((suggestions.error, suggestions.status.text()), before)
        suggestions.sentence_label.setText(before[1])
        self.assertIsNone(self.tooltip(suggestions.sentence_label))
        self.tr.stop()
        self.assertIsNone(self.tooltip(suggestions.status))

    def test_model_issue(self):
        panel = grammar.GrammarCheck(self.root)
        view = panel.issues_view
        original = view.itemDelegate()
        issue = checker.model_issue(0, 4, 'text')
        item = grammar.BookIssue(issue.message, 'en', None, SimpleNamespace(text='TEST'), issue, 'k', 0, 0)
        panel.model.set_issues([item])
        self.tr.start(editor=True)
        for column, expected in ((0, issue.message), (2, '神經網路偵測到可能的錯誤')):
            index = panel.model.index(0, column)
            option = QStyleOptionViewItem()
            view.itemDelegate().initStyleOption(option, index)
            self.assertEqual(option.text, expected)
            self.assertEqual(index.data(), issue.message)
        self.assertEqual(panel.model.issue_for_row(0), item)
        panel.model.set_issues([item._replace(issue=issue._replace(source='rule'))])
        view.itemDelegate().initStyleOption(option, panel.model.index(0, 2))
        self.assertEqual(option.text, issue.message)
        self.tr.stop()
        self.assertIs(view.itemDelegate(), original)

    def test_vocabulary(self):
        with patch.object(models, 'models_dir', return_value=config_dir):
            urls, hashes = models.files_to_download('gec-t5-small', 'cpu')
        url = next(url for url, (_, desc) in urls.items() if desc == 'Vocabulary')
        with patch.object(download.ProgressBar, 'start_request'):
            dialog = download.DownloadResources('TEST', 'TEST', {url: urls[url]}, self.root, hashes)
            self.addCleanup(dialog.reject)
            dialog.show()
            bar = dialog.bars[0]
            before = bar.desc, bar.qurl, bar.path, bar.expected_sha256
            self.assertEqual(bar.la.text(), 'Vocabulary')
            self.tr.start(editor=True)
            self.assertEqual(bar.la.text(), '詞彙')
            self.assertEqual(before, (bar.desc, bar.qurl, bar.path, bar.expected_sha256))
            other = download.DownloadResources('TEST', 'TEST', {url: urls[url]}, self.root)
            self.addCleanup(other.reject)
            other.show()
            self.assertEqual(other.bars[0].la.text(), 'Vocabulary')

    def test_documentation(self):
        bad = '[B]broken'
        fallback = TranslatedStringWithRaw('good', bad, 'good', bad, 'id')
        literal = 'Documentation containing the error:'
        docs = {name: SimpleNamespace(doc=text) for name, text in (('bad', bad), ('en', fallback), ('literal', literal))}
        dialog = DocViewer(FFMLProcessor(), docs, lambda *args, **kwargs: 'Built-in')
        self.addCleanup(dialog.close)
        dialog.show()
        view = dialog.doc_viewer_widget
        self.tr.start()
        for name, label, expected in (
                ('bad', '*Template documentation markup error*:', '範本說明文件的標記有誤'),
                ('bad', literal, '說明文件包含錯誤：'),
                ('literal', literal, None),
                ('en', 'Showing the documentation in English because of the FFML error:', '因發生 FFML 錯誤，改以英文顯示說明文件：')):
            dialog.show_function(name)
            before = view.toHtml()
            self.app.processEvents()
            cursor = view.document().find(label)
            self.assertFalse(cursor.isNull())
            cursor.setPosition(cursor.selectionStart() + 3)
            pos = view.cursorRect(cursor).center()
            self.assertEqual(self.tooltip(view.viewport(), pos), expected)
            self.assertEqual(view.toHtml(), before)
        self.tr.stop()
        self.assertIsNone(self.tooltip(view.viewport(), pos))


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(EditorDisplayTests))
    raise SystemExit(not result.wasSuccessful())
