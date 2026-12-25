import sys
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import ui
from calibre.constants import numeric_version
from calibre.db.legacy import LibraryDatabase
from calibre.ebooks.metadata.book.base import Metadata
from calibre.gui2 import Application
from calibre.gui2.dialogs.template_dialog import TemplateDialog
from calibre.utils.formatter_functions import formatter_functions
from calibre_plugins.traditional_chinese_supplement.template_display import CATEGORIES
from qt.core import QDialog, QEvent, QHelpEvent, QTimer, QToolTip, QWidget


@unittest.skipUnless(numeric_version == (9, 21, 0), '僅適用於 calibre 9.21.0')
class TemplateDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Application.instance() or Application([])

    def setUp(self):
        self.tr = ui.TranslationFilter()
        self.addCleanup(self.tr.stop)
        self.enterContext(patch.object(ui, 'get_lang', return_value='zh_TW'))

    def dialog(self):
        gui = QWidget()
        self.addCleanup(gui.close)
        gui.current_db = Mock()
        gui.current_view = lambda: SimpleNamespace(selectionModel=lambda: SimpleNamespace(selectedRows=lambda: []))
        self.enterContext(patch('calibre.gui2.ui.get_gui', return_value=gui))
        dialog = TemplateDialog(gui, 'program: 1+2', mi=Metadata('Template output', ['Arithmetic']))
        self.addCleanup(dialog.close)
        dialog.show()
        self.app.processEvents()
        return dialog

    def tooltip(self, widget):
        pos = widget.rect().center()
        with patch.object(QToolTip, 'showText') as show:
            self.app.sendEvent(widget, QHelpEvent(QEvent.Type.ToolTip, pos, widget.mapToGlobal(pos)))
            return show.call_args.args[1] if show.called else None

    def test_builtin_categories_and_aliases(self):
        d = self.dialog()
        functions = formatter_functions().get_builtins_and_aliases()

        def select(name):
            index = d.function.findData(name)
            self.assertGreaterEqual(index, 0)
            d.function.setCurrentIndex(index)
            f = d.builtins[name]
            return (d.current_function_name, d.function.currentText(), d.function.currentData(),
                    f.name, f.category, tuple(f.aliases),
                    d.textbox.toPlainText(), d.source_code.toPlainText(), d.template_value.cellWidget(0, 2).text())

        def help_text():
            return d.func_type.text(), d.func_type.toolTip(), d.documentation.toHtml()

        before = {name: select(name) for name in functions}
        self.tr.start()
        seen = set()
        for name, function in functions.items():
            self.assertEqual(select(name), before[name], name)
            expected = None
            if function.category in CATEGORIES:
                seen.add(function.category)
                expected = '分類：' + CATEGORIES[function.category]
            if function.aliases:
                expected += '<br>別名：' + ', '.join(a + '()' for a in (*function.aliases, function.name))
            original_help = help_text()
            self.assertEqual(self.tooltip(d.func_type), expected, name)
            self.assertEqual(help_text(), original_help)
        self.assertEqual(len(seen), 15)
        select('count')
        self.assertEqual(self.tooltip(d.func_type), '分類：清單操作<br>別名：count(), list_count()')
        self.assertIsNone(self.tooltip(d.textbox))
        with patch.dict(d.builtins, count=SimpleNamespace(category='Arithmetic', aliases=['count'])):
            self.assertIsNone(self.tooltip(d.func_type))
        self.assertFalse(self.tr.failures)
        self.tr.stop()
        self.assertIsNone(self.tooltip(d.func_type))

    def test_errors_and_identical_literal_results_are_untouched(self):
        d = self.dialog()
        field = d.template_value.cellWidget(0, 2)

        def output(program):
            d.display_values(program)
            return field.text(), field.toolTip(), field.statusTip(), field.whatsThis(), field.styleSheet()

        before = {program: output(program) for program in (
            'program: break', 'program: invalid', 'program: 1/0', 'program: else', "program: field('unknown')")}
        self.tr.start()
        for program, expected in before.items():
            self.assertTrue(expected[0], program)
            for source in (program, 'program: "' + expected[0] + '"'):
                self.assertEqual(output(source), expected, source)
                self.assertIsNone(self.tooltip(field))
        self.assertFalse(self.tr.failures)

    def test_show_dialog_title_only(self):
        show = formatter_functions().get_builtins()['show_dialog']
        with TemporaryDirectory() as library, closing(LibraryDatabase(library)) as db:
            bid = db.create_book_entry(Metadata('Template output', ['Arithmetic']))
            mi = db.new_api.get_metadata(bid)
            captured = []

            def close():
                dialog = self.app.activeModalWidget()
                captured.append((dialog.windowTitle(), dialog.display.toHtml()))
                if accept:
                    dialog.accept()
                else:
                    dialog.reject()

            for enabled in (False, True):
                if enabled:
                    self.tr.start()
                for accept in (True, False):
                    QTimer.singleShot(0, close)
                    result = show.evaluate(None, {}, mi, {}, '<b>Template output</b>')
                    self.assertEqual(result, '1' if accept else '')
            self.assertEqual([title for title, _ in captured], ['Template output'] * 2 + ['範本輸出'] * 2)
            self.assertEqual(len({html for _, html in captured}), 1)
            self.assertIn('Template output', captured[0][1])
        other = QDialog()
        other.setWindowTitle('Template output')
        other.show()
        self.assertEqual(other.windowTitle(), 'Template output')
        other.close()
        self.assertFalse(self.tr.failures)


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TemplateDisplayTests))
    raise SystemExit(not result.wasSuccessful())
