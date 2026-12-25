import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from html import unescape

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import plugin
from calibre_plugins.traditional_chinese_supplement import ui
from calibre_plugins.traditional_chinese_supplement.main import TranslationTool
from calibre.gui2 import Application
from calibre.gui2.tweak_book import grammar
from calibre.gui2.tweak_book.check import Check, Delegate, build_error_message
from calibre.ebooks.oeb.polish.check import accessibility as a, css
from calibre.ebooks.oeb.polish.check.base import BaseError
from qt.core import QAction, QLabel, QMainWindow, QStyleOptionViewItem, Qt, QWidget


class EditorDiagnosticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Application.instance() or Application([])

    def test_native_grammar_panels_and_existing_actions(self):
        root = type('EditorWindow', (QMainWindow,), {'__module__': 'calibre.gui2.tweak_book.ui'})()
        rewrite = QAction('Rewrite suggestions', root)
        rewrite.setData('rewrite-suggestions')
        check = QAction('Check &grammar', root)
        check.setData('grammar-check-book')
        with patch.object(ui, 'get_lang', return_value='zh_TW'):
            tool = TranslationTool()
        windows = []
        try:
            root.show()
            self.app.processEvents()
            self.assertEqual(rewrite.text(), '改寫建議')
            self.assertEqual(check.text(), '檢查文法(&G)')
            self.assertEqual(rewrite.data(), 'rewrite-suggestions')
            self.assertEqual(check.data(), 'grammar-check-book')
            panel = grammar.RewriteSuggestionsPanel(root)
            windows.append(panel)
            panel.show()
            panel.update_target()
            self.assertIn('將游標放在 HTML', panel.suggestions.status.text())
            self.assertEqual(set(panel.suggestions.kind_boxes), {'grammar', 'fluency', 'clarity', 'simplify', 'formal', 'paraphrase'})
            checker = grammar.GrammarCheck(root)
            windows.append(checker)
            self.assertEqual(checker.windowTitle(), '檢查文法')
            self.assertIn('重新檢查書籍', '\n'.join(c.toolTip() for c in checker.findChildren(QWidget)))
        finally:
            for window in windows:
                window.close()
            tool.translator.stop()
            root.close()

    def test_accessibility_messages_help_and_locations(self):
        def checks():
            errors = [a.MissingAltText('OEBPS/Text/cover.xhtml', [8]),
                      a.MissingAccessibilityMetadata('OEBPS/content.opf', ['schema:accessMode']),
                      a.MissingAccessibilitySummary('OEBPS/content.opf'),
                      a.MissingRole('OEBPS/nav.xhtml', [12]),
                      a.MissingLanguage([('chapter.xhtml', 3)], 'zh-TW'),
                      a.MissingPackageLanguage('content.opf', 2, 'zh-TW'),
                      a.SkippedHeadingLevel('chapter.xhtml', [4, 18]),
                      a.MissingAltText('x.xhtml', [1, 2])]
            if hasattr(css, 'lint_css'):
                code = 'p{what:red}'
                problem = css.lint_css(code).problems[0]
                errors.append(css.problem_to_error(problem, css.Job('what.css', code, 10)))
            return errors

        def check_state():
            return (BaseError.__init__, getattr(css, 'message_to_error', None),
                    getattr(css, 'problem_to_error', None), getattr(css, 'translated_message', None),
                    getattr(css, 'lint_css', None), tuple(getattr(css, 'LINT_RULES', {}).items()),
                    {(cls, attr): vars(cls).get(attr) for cls in classes
                     for attr in ('HELP', 'RULE_NAME', 'INDIVIDUAL_FIX')})

        original = checks()
        classes = {cls for name, module in tuple(sys.modules.items())
                   if name.startswith('calibre.ebooks.oeb.polish.check.')
                   for cls in vars(module).values()
                   if isinstance(cls, type) and issubclass(cls, BaseError) and cls.__module__ == name}
        state = check_state()
        style, selection = Delegate.initStyleOption, Check.current_item_changed
        with patch.object(ui, 'get_lang', return_value='zh_TW'):
            tool = TranslationTool()
        panel = None
        try:
            self.assertEqual(state, check_state())
            errors = checks()
            self.assertEqual([vars(e) for e in original], [vars(e) for e in errors])
            panel = Check()
            with patch('calibre.gui2.tweak_book.check.show_accessibility_problems', return_value=True):
                panel.populate(errors)
            self.assertEqual(panel.items.count(), len(errors))
            for row in range(panel.items.count()):
                item = panel.items.item(row)
                error = item.data(Qt.ItemDataRole.UserRole)
                self.assertTrue(any(error is e for e in errors))
                panel.items.setCurrentRow(row)
                option = QStyleOptionViewItem()
                panel.delegate.initStyleOption(option, panel.items.indexFromItem(item))
                self.assertRegex(option.text, '[一-鿿]')
                self.assertTrue(option.text.endswith('[' + error.name + ']'))
                self.assertEqual(item.text(), build_error_message(error))
                self.assertIn(error.msg, build_error_message(error, True, True))
                self.assertIn(error.name, panel.help.toPlainText())
                self.assertIn('href="activate:item', panel.help.toHtml())
                self.assertIn('href="run:check"', panel.help.toHtml())
                if isinstance(error, a.MissingAltText):
                    self.assertIn('圖片應使用 alt 屬性', panel.help.toPlainText())
                    self.assertIn('aria-hidden="true"', panel.help.toPlainText())
                    if len(error.all_locations) > 1:
                        self.assertTrue(option.text.startswith('2 張圖片缺少替代文字'))
                elif isinstance(error, a.MissingAccessibilityMetadata):
                    self.assertIn('無障礙中繼資料', panel.help.toPlainText())
                    self.assertIn('schema:accessMode', panel.help.toPlainText())
                elif getattr(error, 'css_rule_id', None):
                    self.assertIn('未知的屬性「what」', panel.help.toPlainText())
                    self.assertIn('https://stylelint.io/user-guide/rules/property-no-unknown', panel.help.toHtml())
            self.assertEqual([vars(e) for e in original], [vars(e) for e in errors])
            self.assertEqual(state, check_state())
            tool.translator.stop()
            self.assertIs(Delegate.initStyleOption, style)
            self.assertIs(Check.current_item_changed, selection)
            for row in range(panel.items.count()):
                panel.items.setCurrentRow(row)
                error = panel.error_for_item(panel.items.currentItem())
                if isinstance(error, a.MissingAltText):
                    self.assertIn(unescape(error.HELP), panel.help.toPlainText())
            self.assertEqual(state, check_state())
        finally:
            if panel is not None:
                panel.close()
            tool.translator.stop()


result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(EditorDiagnosticsTests))
if not result.wasSuccessful():
    raise SystemExit(1)
