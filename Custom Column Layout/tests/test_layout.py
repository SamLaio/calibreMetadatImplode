import importlib.util
import sys
import unittest
from collections import ChainMap
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from calibre.constants import config_dir, numeric_version


sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[2]
if (root / 'dist').resolve() not in Path(config_dir).resolve().parents:
    raise SystemExit('請使用 dist 下的獨立 CALIBRE_CONFIG_DIRECTORY。')
spec = importlib.util.spec_from_file_location(
    'calibre_plugins.custom_column_layout', root / 'Custom Column Layout/src/__init__.py')
plugin = sys.modules[spec.name] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)

from calibre.db.legacy import LibraryDatabase
from calibre.ebooks.metadata.book.base import Metadata
from calibre.gui2 import Application, custom_column_widgets as columns
from calibre.gui2.dialogs import metadata_bulk
from calibre.gui2.metadata import single
from calibre_plugins.custom_column_layout import layout, settings, ui
from qt.core import QApplication, QGridLayout, QGroupBox, QLabel, Qt, QWidget, QWIDGETSIZE_MAX


@unittest.skipUnless(numeric_version == (9, 21, 0), '僅適用於 calibre 9.21.0')
class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or Application([])

    def setUp(self):
        self.enterContext(patch('socket.socket.connect', side_effect=AssertionError('測試不可連線')))
        self.addCleanup(layout.uninstall)

    def test_hooks(self):
        native = columns.get_custom_columns_to_display_in_editor
        original = single.populate_metadata_page
        bulk = metadata_bulk.populate_metadata_page
        layout.install()
        wrapped = single.populate_metadata_page
        layout.install()
        self.assertIs(single.populate_metadata_page, wrapped)
        with patch.object(settings, 'options', return_value=(['#x'], {})):
            with self.assertRaises(AttributeError):
                wrapped(None, None, None)
        self.assertIs(columns.get_custom_columns_to_display_in_editor, native)
        with patch.object(single, 'populate_metadata_page', wraps=wrapped) as other:
            layout.uninstall()
            layout.uninstall()
            self.assertIs(single.populate_metadata_page, other)
            self.assertIs(metadata_bulk.populate_metadata_page, bulk)
        single.populate_metadata_page = original

    def test_order_only_for_current_page(self):
        current, other = object(), object()
        native = ['#a', '#b']

        def page(layout, db):
            self.assertEqual(columns.get_custom_columns_to_display_in_editor(other), native)
            self.assertEqual(columns.get_custom_columns_to_display_in_editor(db), ['#b', '#a'])
            self.assertEqual(columns.get_custom_columns_to_display_in_editor(db), native)
            return [], []

        with patch.object(columns, 'get_custom_columns_to_display_in_editor', return_value=native), \
                patch.object(settings, 'options', return_value=(['#b'], {})), \
                patch.object(single, 'populate_metadata_page', page):
            layout.install()
            single.populate_metadata_page(None, current)
            layout.uninstall()
            self.assertIs(single.populate_metadata_page, page)

    def test_comment_types(self):
        folder = self.enterContext(TemporaryDirectory(dir=config_dir))
        with closing(LibraryDatabase(folder)) as db:
            for key, kind in (('html', 'html'), ('markdown', 'markdown'), ('long', 'long-text'), ('short', 'short-text')):
                db.create_custom_column(key, key, 'comments', False, display={'interpret_as': kind})
        db = self.enterContext(closing(LibraryDatabase(folder)))
        config = settings.ConfigWidget(db)
        self.addCleanup(config.close)
        choices = {'#html': True, '#markdown': True, '#long': True, '#short': False}
        self.assertEqual(set(config.order()), set(choices))
        for i, key in enumerate(config.order()):
            self.assertEqual(config.tree.topLevelItem(i).checkState(2) == Qt.CheckState.Checked, choices[key])
        layout.install()
        for above in (True, False):
            page = QWidget()
            self.addCleanup(page.close)
            grid = QGridLayout(page)
            with patch.object(settings, 'options', return_value=([], dict.fromkeys(choices, above))):
                fields, _ = single.populate_metadata_page(grid, db, None, parent=page)
            self.app.processEvents()
            for field in fields:
                first = field.widgets[0]
                if field.col_metadata['label'] == 'short':
                    self.assertIsInstance(first, QLabel)
                    self.assertEqual(first.maximumWidth() == QWIDGETSIZE_MAX, above)
                    continue
                self.assertIsInstance(first, QGroupBox)
                if above:
                    self.assertEqual(first.title(), columns.label_string(field.col_metadata['name']))
                else:
                    self.assertEqual(first.title(), '')
                    inner, = [g for g in grid.children() if g.indexOf(first) >= 0]
                    label = inner.itemAtPosition(0, 0).widget()
                    self.assertIs(label.buddy(), field._tb if isinstance(field, columns.LongText) else field._tb.editor)

    def test_reload_matches_reopening(self):
        folder = self.enterContext(TemporaryDirectory(dir=config_dir))
        with closing(LibraryDatabase(folder)) as db:
            db.create_custom_column('series', '系列 & 編號' * 10, 'series', False)
            db.create_custom_column('text', '文字', 'text', False)
            db.create_custom_column('notes', '筆記', 'comments', False)
            db.create_custom_column('long', '摘要' * 20, 'comments', False, display={'interpret_as': 'long-text'})
            db.create_custom_column('rating', '評分', 'rating', False)
            ids = [db.create_book_entry(Metadata(name, ['作者'])) for name in ('甲', '乙')]
        db = self.enterContext(closing(LibraryDatabase(folder)))
        db.data.refresh()
        keys = ['#series', '#text', '#rating', '#notes', '#long']
        options = self.enterContext(patch.object(settings, 'options'))
        self.enterContext(patch.object(single, 'confirm', return_value=True))
        self.enterContext(patch.object(single.MetadataSingleDialog, 'use_two_columns_for_custom_metadata', return_value=True))

        def configure(dialog):
            dialog.findChild(layout.LayoutButton).reload_requested = True
            return True

        def editor():
            dialog = cls(db, editing_multiple=True)
            self.addCleanup(dialog.close)
            dialog.set_current_callback = None
            dialog.id_list, dialog.current_row = ids, 0
            dialog.do_one(delta=0, apply_changes=False)
            dialog.show()
            tabs = dialog.central_widget
            for i in range(tabs.count()):
                if tabs.widget(i).isAncestorOf(dialog.custom_metadata_widgets_parent):
                    tabs.setCurrentIndex(i)
            self.app.processEvents()
            return dialog

        def snapshot(dialog):
            grid = dialog.custom_metadata_widgets_parent.layout()
            result = [grid.getItemPosition(i) for i in range(grid.count())]
            result.append([grid.rowStretch(i) for i in range(result[-1][0] + 1)])
            for i, field in enumerate(dialog.custom_metadata_widgets):
                inner = grid.itemAt(i).layout()
                result.append((field.col_metadata['label'], inner.columnMinimumWidth(0)))
                for j in range(inner.count()):
                    w = inner.itemAt(j).widget()
                    result.append((inner.getItemPosition(j), type(w)))
                    if isinstance(w, QLabel):
                        result.append((w.text(), w.maximumWidth(), w.textFormat(), w.wordWrap(),
                                       w.alignment(), w.sizePolicy().horizontalPolicy()))
                    elif isinstance(w, QGroupBox):
                        result.append(w.title())
            return result

        layout.install(configure)
        for cls in (single.MetadataSingleDialog, single.MetadataSingleDialogAlt1, single.MetadataSingleDialogAlt2):
            with self.subTest(dialog=cls.__name__):
                options.return_value = (keys, dict.fromkeys(keys, False))
                dialog = editor()
                tab = dialog.central_widget.currentIndex()
                button = dialog.findChild(layout.LayoutButton)
                fields = dict(zip(keys, dialog.custom_metadata_widgets))
                dialog.title.setText('暫存書名')
                fields['#text'].editor.setText('暫存文字')
                fields['#notes'].setter('暫存筆記')
                for order, above in ((keys[::-1], True), (keys, False), ([], True)):
                    options.return_value = (order, dict.fromkeys(keys, above))
                    with patch.object(dialog, 'set_custom_metadata_tab_order', wraps=dialog.set_custom_metadata_tab_order) as tabs:
                        button.open_settings()
                    tabs.assert_called_once()
                    self.app.processEvents()
                    fresh = editor()
                    self.assertEqual(snapshot(dialog), snapshot(fresh))
                    fresh.close()
                    self.assertEqual(dialog.central_widget.currentIndex(), tab)
                    self.assertEqual(dialog.title.text(), '暫存書名')
                    self.assertEqual(fields['#text'].getter(), '暫存文字')
                    self.assertIn('暫存筆記', fields['#notes'].getter())
                    self.assertEqual(set(dialog.custom_metadata_widgets), set(fields.values()))
                grid = dialog.custom_metadata_widgets_parent.layout()
                grid.addWidget(QLabel(), grid.rowCount(), 0)
                before = snapshot(dialog)
                with patch.object(layout, 'warning_dialog') as warning:
                    button.open_settings()
                warning.assert_called_once()
                self.assertEqual(snapshot(dialog), before)
                dialog.do_one(delta=1, apply_changes=False)
                self.assertEqual(dialog.title.text(), '乙')
                dialog.close()
                self.assertEqual(db.new_api.field_for('title', ids[0]), '甲')
                self.assertIsNone(db.new_api.field_for('#notes', ids[0]))
                self.assertIsNone(db.new_api.field_for('#text', ids[0]))

    def test_editors(self):
        folder = self.enterContext(TemporaryDirectory(dir=config_dir))
        with closing(LibraryDatabase(folder)) as db:
            create = db.new_api.create_custom_column
            create('lists', 'Hardcover 書單', 'text', True)
            create('rating', 'Hardcover 評分', 'rating', False, display={'allow_half_stars': True})
            create('series', '閱讀 & <b>類別</b>叢書', 'series', False)
            create('short', '短名', 'text', False)
            create('notes', '完整註解 & <b>筆記</b>' + '很長的標題' * 20, 'comments', False)
            create('hidden', '隱藏', 'int', False)
            ids = [db.create_book_entry(Metadata(name, ['作者'])) for name in ('甲', '乙')]
        db = self.enterContext(closing(LibraryDatabase(folder)))
        db.new_api.set_field('#lists', {ids[0]: ['待讀'], ids[1]: ['推薦']})
        db.new_api.set_field('#rating', {ids[0]: 7, ids[1]: 8})
        db.prefs['edit_metadata_ignore_display_order'] = False
        db.prefs['edit_metadata_custom_columns_to_display'] = [
            ('#hidden', False), ('#short', True), ('#rating', True), ('#notes', True),
            ('#lists', True), ('#series', True)]
        db.data.refresh()

        def state():
            return (list(db.new_api.backend.execute('SELECT * FROM custom_columns')),
                    db.prefs['edit_metadata_custom_columns_to_display'],
                    [db.new_api.field_for(k, i) for k in ('#lists', '#rating', '#series') for i in ids])

        before = state()
        native = layout.native_order(db)
        saved = ['#lists', '#deleted', '#hidden', '#lists', '#rating', '#series']
        ordered = ['#lists', '#rating', '#series', '#short', '#notes']
        self.assertEqual(layout.order_fields(native, saved), ordered)
        self.enterContext(patch.object(metadata_bulk.MetadataBulkDialog, 'exec', return_value=0))
        self.enterContext(patch.object(single, 'confirm', return_value=True))
        action = SimpleNamespace(interface_action_base_plugin=plugin.CustomColumnLayout(None))
        ui.CustomColumnLayoutAction.initialization_complete(action)
        for cls in (single.MetadataSingleDialog, single.MetadataSingleDialogAlt1,
                    single.MetadataSingleDialogAlt2, metadata_bulk.MetadataBulkDialog):
            bulk = cls is metadata_bulk.MetadataBulkDialog
            manual = {key: key == '#short' for key in native}
            for order, wrap, elide in (([], manual, True), (saved, {}, True), (saved, {}, False)):
                with self.subTest(dialog=cls.__name__, wrap=wrap, elide=elide), \
                        patch.object(settings, 'options', return_value=(order, wrap)), \
                        patch.object(columns, 'gprefs', ChainMap({'edit_metadata_elide_labels': elide}, columns.gprefs)):
                    if bulk:
                        dialog = cls(None, [0, 1], SimpleNamespace(db=db), 0, lambda: None)
                        fields = dialog.custom_column_widgets
                    else:
                        dialog = cls(db, editing_multiple=True)
                        dialog.set_current_callback = None
                        dialog.id_list, dialog.current_row = ids, 0
                        dialog.do_one(delta=0, apply_changes=False)
                        fields = dialog.custom_metadata_widgets
                    try:
                        dialog.show()
                        tabs = dialog.central_widget
                        buttons = dialog.findChildren(layout.LayoutButton)
                        if bulk:
                            self.assertFalse(buttons)
                        if tabs:
                            for i in range(tabs.count()):
                                if tabs.widget(i).isAncestorOf(fields[0].widgets[0]):
                                    tabs.setCurrentIndex(i)
                        self.app.processEvents()
                        if not bulk:
                            button, = buttons
                            row = dialog.button_box_layout
                            self.assertEqual(row.indexOf(button), row.indexOf(dialog.data_files_button) + 1)
                            self.assertFalse(button.autoDefault())
                            self.assertTrue(button.isVisible())
                            self.assertGreater(button.x(), dialog.data_files_button.geometry().right())
                            if tabs.count() > 1:
                                index = tabs.currentIndex()
                                tabs.setCurrentIndex((index + 1) % tabs.count())
                                self.assertFalse(button.isVisible())
                                tabs.setCurrentIndex(index)
                                self.assertTrue(button.isVisible())
                        keys = ['#' + f.col_metadata['label'] for f in fields]
                        self.assertEqual(keys, [k for k in (ordered if order else native) if not (bulk and k == '#notes')])
                        for key, field in zip(keys, fields):
                            if key == '#notes':
                                box, = field.widgets
                                self.assertIsInstance(box, QGroupBox)
                                title = columns.label_string(field.col_metadata['name'].replace('&', '&&'))
                                self.assertEqual(box.title(), '')
                                grid, = [g for g in box.parentWidget().findChildren(QGridLayout) if g.indexOf(box) >= 0]
                                label = grid.itemAtPosition(0, 0).widget()
                                self.assertIsInstance(label, QLabel)
                                self.assertEqual(label.text(), title + ':')
                                self.assertEqual(label.textFormat(), Qt.TextFormat.PlainText)
                                self.assertEqual(label.toolTip(), box.toolTip())
                                self.assertIs(label.buddy(), field._tb.editor)
                                if wrap.get(key, True):
                                    self.assertTrue(label.wordWrap())
                                    self.assertGreater(label.height(), label.fontMetrics().height())
                                    self.assertLess(label.geometry().bottom(), box.y())
                                    self.assertLess(box.width(), dialog.width())
                                else:
                                    self.assertTrue(label.alignment() & Qt.AlignmentFlag.AlignTop)
                                    self.assertLess(label.geometry().right(), box.x())
                                continue
                            for label, editor in zip(field.widgets[::2], field.widgets[1::2]):
                                self.assertIs(label.buddy(), editor)
                                if not label.text():
                                    continue
                                if wrap.get(key, key != '#short'):
                                    self.assertIn(field.col_metadata['name'].replace('&', '&&'), label.text())
                                    self.assertEqual(label.textFormat(), Qt.TextFormat.PlainText)
                                    self.assertLess(label.geometry().bottom(), editor.y())
                                    self.assertEqual(label.x(), editor.x())
                                else:
                                    self.assertLess(label.geometry().right(), editor.x())
                        editors = dict(zip(keys, fields))
                        if bulk:
                            editors['#lists'].removing_widget.checkbox.click()
                            self.assertTrue(editors['#lists'].a_c_checkbox.isChecked())
                        else:
                            dialog.do_one(delta=1, apply_changes=False)
                            self.assertEqual(editors['#lists'].getter(), ['推薦'])
                            self.assertEqual(editors['#rating'].getter(), 8)
                            editors['#rating'].clear_button.click()
                            self.assertFalse(editors['#rating'].getter())
                    finally:
                        dialog.close()
                        dialog.deleteLater()
                        self.app.processEvents()
                    self.assertEqual(layout.native_order(db), native)
                    self.assertEqual(state(), before)


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(LayoutTests)
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
