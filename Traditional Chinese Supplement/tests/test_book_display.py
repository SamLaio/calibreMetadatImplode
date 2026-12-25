import sys
import unittest
from contextlib import closing
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import ui
from test_display_921 import painted
from calibre.constants import config_dir, numeric_version
from calibre.customize import ui as plugins
from calibre.gui2 import Application
from calibre_plugins.traditional_chinese_supplement import book_display as book
from qt.core import (QApplication, QCheckBox, QDialog, QEvent, QHelpEvent, QLabel, QLineEdit,
                     QPoint, QTextCursor, QTimer, QToolTip, Qt)


@unittest.skipUnless(numeric_version == (9, 21, 0), '僅適用於 calibre 9.21.0')
class BookDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or Application([])

    def setUp(self):
        self.enterContext(patch('socket.socket.connect', side_effect=AssertionError('測試不可連線')))
        self.tr = ui.TranslationFilter()
        self.addCleanup(self.tr.stop)

    def enable(self, *widgets):
        self.tr.start()
        for widget in widgets:
            self.addCleanup(widget.close)
            widget.show()
        self.app.processEvents()
        self.assertFalse(self.tr.failures)

    def test_plugin_descriptions_keep_model_and_search(self):
        from calibre.gui2.preferences.plugins import ConfigWidget

        w = ConfigWidget(None)
        w.genesis(None)
        view = w.plugin_view
        model, original = view.model(), view.itemDelegate()
        rows = []
        for i in range(model.rowCount()):
            category = model.index(i, 0)
            for j in range(model.rowCount(category)):
                index = model.index(j, 0, category)
                plugin = index.data(Qt.ItemDataRole.UserRole)
                rows.append((index, index.data(), plugin, plugin.description))
        self.enable(w)
        seen = set()
        for index, raw, plugin, description in rows:
            expected = index.data()
            if description in book.DESCRIPTIONS:
                self.assertEqual(index.data(), raw)
                expected = raw.split('\n')[0] + '\n' + book.DESCRIPTIONS[description]
                self.assertTrue(model.find(description[:24]).isValid())
                disabled = raw.replace('\n', '\u2028') + '外掛已停用'
                self.assertEqual(book.plugin_description(index, disabled), expected.replace('\n', '\u2028') + '外掛已停用')
                seen.add(description)
            self.assertEqual(painted(view, index).replace('\u2028', '\n'), expected)
            self.assertEqual(plugin.description, description)
        self.assertEqual(len(seen), 14)
        foreign = Mock()
        foreign.data.return_value = SimpleNamespace(description=next(iter(seen)), plugin_path=None)
        text = 'Test\u2028' + foreign.data.return_value.description
        self.assertEqual(book.plugin_description(foreign, text), text)
        self.tr.stop()
        self.assertIs(view.itemDelegate(), original)
        for index, raw, plugin, description in rows:
            self.assertEqual((index.data(), plugin.description), (raw, description))

    def test_conversion_and_amazon_keep_options(self):
        from calibre.ebooks.conversion.plumber import Plumber
        from calibre.gui2.convert import txt_input, txt_output
        from calibre.utils.logging import Log

        def form(module, source, target):
            p = Plumber('test.' + source, 'test.' + target, Log(), dummy=True)
            return module.PluginWidget(None, p.get_option_by_name, p.get_option_help)

        inp, out = form(txt_input, 'txt', 'epub'), form(txt_output, 'epub', 'txt')
        items = inp.opt_markdown_extensions
        index = next(items.model().index(i, 0) for i in range(items.count())
                     if items.item(i).data(Qt.ItemDataRole.UserRole) == 'smarty')
        combos = inp.opt_formatting_type, out.opt_txt_output_formatting
        for combo in combos:
            combo.setCurrentIndex(combo.findText('textile'))
        amazon = next(p for p in plugins.initialized_plugins() if type(p).__name__ == 'Amazon').config_widget()
        country, server = amazon.widgets[:2]
        server.setCurrentIndex(server.findData('ddg'))

        def state():
            return (inp.commit(False), out.commit(False), index.data(), index.data(Qt.ItemDataRole.CheckStateRole),
                    country.currentData(), server.currentData(), server.currentText())

        before = state()
        self.enable(inp, out, amazon)
        self.assertEqual(painted(items, index), 'smarty - ' + book.SMARTY[1])
        self.assertIn(book.SMARTY[1], items.toolTip())
        for widget in (combos[0], inp.label_3):
            self.assertIn(book.TEXTILE_IN[1], widget.toolTip())
        for widget in (combos[1], out.label_4):
            self.assertIn(book.TEXTILE_OUT[1], widget.toolTip())
        self.assertEqual(painted(server, server.model().index(server.currentIndex(), 0)), book.DDG[1])
        for widget in (server, amazon.memory[1]):
            self.assertEqual(widget.toolTip(), book.AMAZON[1])
        self.assertEqual([c.currentText() for c in combos], ['textile', 'textile'])
        self.assertEqual(state(), before)

    def test_builtin_encoding_dialog_only(self):
        plugin = next(p for p in plugins.initialized_plugins() if type(p).__name__ == 'HTML2ZIP')
        before = plugins.plugin_customization(plugin)

        def configure():
            state = []

            def inspect():
                dialog = self.app.activeModalWidget()
                try:
                    edit = dialog.findChild(QLineEdit)
                    edit.setText('cp1252')
                    state.extend([dialog.findChild(QLabel).text(), edit.text(), dialog.windowTitle(),
                                  [x.isChecked() for x in dialog.findChildren(QCheckBox)]])
                finally:
                    dialog.reject()

            QTimer.singleShot(10, inspect)
            plugin.do_user_config(None)
            return state

        raw = configure()
        other = QDialog()
        other.setWindowTitle(raw[2])
        label = QLabel(raw[0], other)
        self.enable(other)
        self.assertEqual(configure(), [book.ENCODING[1], *raw[1:]])
        self.assertEqual(label.text(), book.ENCODING[0])
        self.assertEqual(plugin.customization_help(), raw[0])
        self.assertEqual(plugins.plugin_customization(plugin), before)

    def test_rule_errors_preserve_clipboard_and_validation(self):
        from calibre.ebooks.html_transform_rules import validate_rule
        from calibre.gui2.dialogs import message_box
        from calibre.gui2.html_transform_rules import RuleEdit

        editor = RuleEdit(None)
        cases = [('is', '', [], book.MISSING[1]), ('css', 'p:hover', [], book.DYNAMIC[1].format('p:hover')),
                 ('is', 'p', [], book.EMPTY[1] + '\n' + book.NO_ACTIONS[1]),
                 ('is', 'p', [{'type': 'rename', 'data': ''}], book.INVALID[1])]

        def errors(enabled):
            results = []
            labels = []

            def inspect():
                box = self.app.activeModalWidget()
                try:
                    with patch.object(message_box, 'QApplication') as fake:
                        box.copy_to_clipboard()
                        results.append((box.windowTitle(), box.msg.text(), fake.clipboard.return_value.setText.call_args))
                    if hasattr(box, '_rule_help') and box._rule_help.isVisible():
                        labels.append((box._rule_help.text(), box._rule_help.textFormat()))
                finally:
                    box.reject()

            for kind, query, actions, _ in cases:
                editor.rule = {'match_type': kind, 'query': query, 'actions': actions}
                old = editor.rule, validate_rule(editor.rule)
                QTimer.singleShot(10, inspect)
                self.assertFalse(editor.validate())
                self.assertEqual((editor.rule, validate_rule(editor.rule)), old)
            self.assertEqual(labels, [(c[-1], Qt.TextFormat.PlainText) for c in cases] if enabled else [])
            self.assertEqual(len(results), len(cases))
            return results

        before = errors(False)
        self.enable(editor)
        self.assertEqual(errors(True), before)

    def test_book_details_links_and_custom_values(self):
        from calibre.db.legacy import LibraryDatabase
        from calibre.ebooks.metadata.book import render
        from calibre.ebooks.metadata.book.base import Metadata
        from calibre.gui2.book_details import BookInfo

        folder = self.enterContext(TemporaryDirectory(dir=config_dir))
        with closing(LibraryDatabase(folder)) as db:
            db.new_api.create_custom_column('testing', 'Book files', 'text', False,
                                            display={'web_search_template': 'https://example.invalid/{item_value}'})
            ids = [db.create_book_entry(Metadata(title, ['A <B>'])) for title in ('No actions', 'Invalid action')]
        db = self.enterContext(closing(LibraryDatabase(folder))).new_api
        db.set_field('#testing', dict(zip(ids, ('Example', 'Free'))))
        db.set_field('pubdate', dict.fromkeys(ids, datetime(2024, 1, 13, tzinfo=timezone.utc)))
        view = BookInfo(True, None)
        view.resize(620, 400)
        body = view.viewport()
        self.enable(view)
        for bid in ids:
            mi = db.get_metadata(bid)
            mi.path = folder
            fields = [(key, True) for key in ('title', 'authors', 'pubdate', 'path', '#testing')]
            html = render.mi_to_html(mi, field_list=fields, default_author_link=render.NO_SEARCH_LINK,
                                     for_qt=True, item_id_if_has_note=lambda *args: 1)[0]
            view.setHtml(html)
            self.app.processEvents()

            def state():
                return (view.toHtml(), view.toPlainText(), view.last_rendered_html, view.textCursor().selectedText(),
                        list(db.backend.execute('SELECT * FROM custom_columns')), db.field_for('#testing', bid))

            before = state()
            expected = {book.BROWSE[1].format('https://example.invalid/' + before[-1]), book.AUTHOR[1],
                        book.NOTES[1].format('A <B>'), book.FILES[1] + ' — ' + folder,
                        book.DERIVED[1].format('發行日', '2024-01-13', ' 1月 2024')}
            missing = {'<qt>' + escape(s) + '</qt>' for s in expected}
            cursor = QTextCursor(view.document())
            for i in range(view.document().characterCount() - 1):
                cursor.setPosition(i)
                pos = view.cursorRect(cursor).center() + QPoint(2, 0)
                anchor = view.anchorAt(pos)
                if not anchor:
                    continue
                event = QHelpEvent(QEvent.Type.ToolTip, pos, body.mapToGlobal(pos))
                with patch.object(QToolTip, 'showText') as show:
                    self.app.sendEvent(body, event)
                    if show.called:
                        missing.discard(show.call_args.args[1])
                self.assertEqual(view.anchorAt(pos), anchor)
            self.assertFalse(missing)
            self.assertEqual(state(), before)
        for key in ('bad', 'ff', '5b5d', '7b7d', '00' * 5000):
            view.setHtml(f'<a href="notes:{key}" title="Show notes for: A">A</a>')
            pos = view.cursorRect(QTextCursor(view.document())).center() + QPoint(2, 0)
            self.assertEqual(view.anchorAt(pos), 'notes:' + key)
            self.assertIsNone(book.hint(body, QHelpEvent(QEvent.Type.ToolTip, pos, pos)))


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(BookDisplayTests))
    raise SystemExit(not result.wasSuccessful())
