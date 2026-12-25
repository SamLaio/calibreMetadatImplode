import importlib.util
import sys
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
from calibre.utils.config import JSONConfig, config_dir

source = Path(__file__).resolve().parents[1] / 'src'
if source.parents[1] / 'dist' not in Path(config_dir).resolve().parents:
    raise RuntimeError('請將 CALIBRE_CONFIG_DIRECTORY 設為 dist 下的隔離目錄。')

from calibre.db.legacy import LibraryDatabase
from calibre.ebooks.metadata.book.base import Metadata
from calibre.gui2 import Application
from calibre.gui2.metadata import single
from qt.core import QAbstractItemView, QDialog, QDialogButtonBox, QEvent, QModelIndex, QMouseEvent, QPointF, Qt, QTreeWidget

spec = importlib.util.spec_from_file_location('calibre_plugins.custom_column_layout', source / '__init__.py')
package = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = package
spec.loader.exec_module(package)
from calibre_plugins.custom_column_layout import layout, settings


class SettingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Application.instance() or Application([])

    def setUp(self):
        self.enterContext(patch('socket.socket.connect', side_effect=AssertionError('測試不可連線')))
        self.folder = self.enterContext(TemporaryDirectory(prefix='', dir=config_dir))
        self.enterContext(patch.object(settings, 'prefs', JSONConfig('options', self.folder)))
        path = str(Path(self.folder) / 'a')
        with closing(LibraryDatabase(path)) as db:
            db.create_custom_column('z', '書評與推薦清單中特別長的欄名', 'text', False)
            db.create_custom_column('a', '評分', 'rating', False)
            db.create_custom_column('hide', '隱藏', 'text', False)
        self.db = self.enterContext(closing(LibraryDatabase(path)))
        self.native = [['#z', True], ['#hide', False], ['#a', True]]
        self.db.new_api.set_pref('edit_metadata_custom_columns_to_display', self.native)

    def panel(self, db):
        widget = settings.ConfigWidget(db)
        self.addCleanup(widget.close)
        return widget

    def test_no_reload_in_preferences(self):
        plugin = package.CustomColumnLayout(None)
        plugin.actual_plugin_ = SimpleNamespace(gui=SimpleNamespace(current_db=self.db))
        parent = QDialog()
        self.addCleanup(parent.close)

        def edit_settings(config):
            config.show()
            self.app.processEvents()
            panel = config.findChild(settings.ConfigWidget)
            self.assertIsNone(panel.apply_reload)
            self.assertIn('next time', panel.note.text())
            config.reject()

        with patch.object(QDialog, 'exec', edit_settings):
            self.assertFalse(plugin.do_user_config(parent))

    def test_settings_from_editor_preserve_unsaved_changes(self):
        plugin = package.CustomColumnLayout(None)
        plugin.actual_plugin_ = SimpleNamespace(gui=SimpleNamespace(current_db=self.db))
        layout.install(plugin.do_user_config)
        self.addCleanup(layout.uninstall)
        book = self.db.create_book_entry(Metadata('原書名', ['作者']))
        self.db.data.refresh()
        self.enterContext(patch.object(single, 'confirm', return_value=True))

        def editor():
            dialog = single.MetadataSingleDialog(self.db)
            self.addCleanup(dialog.close)
            dialog.set_current_callback = None
            dialog.id_list, dialog.current_row = [book], 0
            dialog.do_one(delta=0, apply_changes=False)
            dialog.show()
            dialog.central_widget.setCurrentIndex(1)
            self.app.processEvents()
            return dialog

        dialog = editor()
        button = dialog.findChild(layout.LayoutButton)
        dialog.title.setText('尚未儲存')
        fields = dialog.custom_metadata_widgets
        fields[0].editor.setText('暫存書評')
        opened = []

        def edit_settings(config):
            config.show()
            self.app.processEvents()
            opened.append(config.parentWidget())
            panel = config.findChild(settings.ConfigWidget)
            panel.down.click()
            panel.tree.currentItem().setCheckState(2, Qt.CheckState.Unchecked)
            if accept:
                config.accept()
            else:
                config.reject()

        for accept in (False, True):
            with patch.object(QDialog, 'exec', edit_settings):
                button.click()
            self.assertIs(opened.pop(), dialog)
            self.assertEqual(settings.options(self.db),
                             (['#a', '#z'], {'#a': False, '#z': False}) if accept else ([], {}))
            self.assertTrue(dialog.isVisible())
            self.assertEqual(dialog.title.text(), '尚未儲存')
            self.assertEqual(self.db.new_api.field_for('title', book), '原書名')
            self.assertIs(dialog.custom_metadata_widgets, fields)
            self.assertEqual(fields[0].getter(), '暫存書評')
            self.assertIsNone(self.db.new_api.field_for('#z', book))
            self.assertEqual(fields[0].col_metadata['label'], 'z')
        dialog.close()
        dialog = editor()
        self.assertEqual(dialog.custom_metadata_widgets[0].col_metadata['label'], 'a')
        button = dialog.findChild(layout.LayoutButton)
        dialog.title.setText('保留書名')
        review = dialog.custom_metadata_widgets[1]
        review.editor.setText('保留書評')
        page = dialog.central_widget.currentWidget()

        def apply_settings(config):
            config.show()
            self.app.processEvents()
            panel = config.findChild(settings.ConfigWidget)
            apply = panel.apply_reload
            self.assertTrue(apply.isVisible())
            self.assertFalse(apply.autoDefault())
            self.assertIn(apply.text(), panel.note.text())
            box = config.findChild(QDialogButtonBox)
            pos = apply.mapTo(config, apply.rect().center())
            for key in (box.StandardButton.Ok, box.StandardButton.Cancel):
                native = box.button(key)
                center = native.mapTo(config, native.rect().center())
                self.assertLess(pos.x(), center.x())
                self.assertLessEqual(abs(pos.y() - center.y()), 1)
            panel.down.click()
            panel.tree.topLevelItem(0).setCheckState(2, Qt.CheckState.Checked)
            apply.click()
            self.assertEqual(settings.options(self.db), (['#a', '#z'], {'#a': False, '#z': False}))

        with patch.object(QDialog, 'exec', apply_settings):
            with patch.object(plugin, 'save_settings', side_effect=OSError), self.assertRaises(OSError):
                button.open_settings()
            self.assertIsNone(button.reload_requested)
            self.assertIs(dialog.custom_metadata_widgets[1], review)
            button.click()
        settings.prefs = JSONConfig('options', self.folder)
        self.assertEqual(settings.options(self.db), ([], {'#a': False, '#z': True}))
        self.assertIsNone(button.reload_requested)
        self.assertTrue(dialog.isVisible())
        self.assertIs(dialog.central_widget.currentWidget(), page)
        self.assertIs(dialog.custom_metadata_widgets[0], review)
        self.assertEqual(review.getter(), '保留書評')
        self.assertEqual(dialog.title.text(), '保留書名')
        self.assertEqual(self.db.new_api.field_for('title', book), '原書名')
        self.assertIsNone(self.db.new_api.field_for('#z', book))

    def test_reorder_reload_and_restore(self):
        layout.install()
        self.addCleanup(layout.uninstall)
        w = self.panel(self.db)
        self.assertEqual(w.order(), ['#z', '#a'])
        self.assertEqual(w.tree.columnCount(), 3)
        self.assertEqual(w.tree.topLevelItem(0).text(0), '書評與推薦清單中特別長的欄名')
        self.assertFalse(w.up.isEnabled())
        self.assertEqual(w.tree.topLevelItem(0).checkState(2), Qt.CheckState.Checked)
        self.assertEqual(w.tree.topLevelItem(1).checkState(2), Qt.CheckState.Unchecked)
        w.down.click()
        self.assertFalse(w.down.isEnabled())
        self.assertEqual(w.order(), ['#a', '#z'])
        self.assertEqual(settings.options(self.db), ([], {}))
        w.tree.topLevelItem(0).setCheckState(2, Qt.CheckState.Checked)
        w.tree.topLevelItem(1).setCheckState(2, Qt.CheckState.Unchecked)
        choices = {'#a': True, '#z': False}
        w.save_settings()
        settings.prefs = JSONConfig('options', self.folder)
        self.assertEqual(settings.options(self.db.new_api), (['#a', '#z'], choices))
        w = self.panel(self.db)
        self.assertEqual(w.order(), ['#a', '#z'])
        self.assertEqual(w.tree.topLevelItem(0).checkState(2), Qt.CheckState.Checked)
        w.tree.topLevelItem(0).setCheckState(2, Qt.CheckState.Unchecked)
        choices['#a'] = False
        w.reset.click()
        self.assertEqual(w.order(), ['#z', '#a'])
        self.assertEqual(w.tree.topLevelItem(1).checkState(2), Qt.CheckState.Unchecked)
        w.down.click()
        w.save_settings()
        self.assertEqual(settings.options(self.db), (['#a', '#z'], choices))
        w.up.click()
        w.save_settings()
        self.assertEqual(settings.options(self.db), ([], choices))
        self.assertEqual(self.db.new_api.pref('edit_metadata_custom_columns_to_display'), self.native)

    def test_drop_in_flat_list(self):
        w = self.panel(self.db)
        self.assertEqual(w.tree.dragDropMode(), QAbstractItemView.DragDropMode.InternalMove)
        self.assertFalse(w.tree.topLevelItem(0).flags() & Qt.ItemFlag.ItemIsDropEnabled)
        model = w.tree.model()
        w.tree.currentItem().setCheckState(2, Qt.CheckState.Unchecked)
        data = model.mimeData(w.tree.selectedIndexes())
        self.assertTrue(model.dropMimeData(data, Qt.DropAction.MoveAction, 2, 0, QModelIndex()))
        self.assertTrue(model.removeRow(0))
        self.assertEqual(w.order(), ['#a', '#z'])
        self.assertTrue(w.reset.isEnabled())
        w.save_settings()
        self.assertEqual(settings.options(self.db), (['#a', '#z'], {'#a': False, '#z': False}))

    def test_click_selects_row_for_move(self):
        w = self.panel(self.db)
        w.show()
        self.app.processEvents()
        tree = w.tree
        item = tree.topLevelItem(1)
        pos = QPointF(tree.visualRect(tree.indexFromItem(item, 2)).center())
        pos.setX(tree.columnViewportPosition(2) + 9)
        left = Qt.MouseButton.LeftButton
        for kind, buttons in ((QEvent.Type.MouseButtonPress, left),
                              (QEvent.Type.MouseButtonRelease, Qt.MouseButton.NoButton)):
            event = QMouseEvent(kind, pos, tree.viewport().mapToGlobal(pos), left, buttons, Qt.KeyboardModifier.NoModifier)
            self.app.sendEvent(tree.viewport(), event)
        self.assertEqual(item.checkState(2), Qt.CheckState.Checked)
        self.assertIs(tree.currentItem(), item)
        w.up.click()
        self.assertIs(tree.topLevelItem(0), item)
        self.assertEqual(item.checkState(2), Qt.CheckState.Checked)

    def test_drop_keeps_moved_item_selected(self):
        w = self.panel(self.db)
        tree = w.tree
        moved = tree.topLevelItem(1)
        tree.setCurrentItem(moved)

        def native_drop(tree, event):
            tree.insertTopLevelItem(0, tree.takeTopLevelItem(1))
            tree.setCurrentItem(tree.topLevelItem(1))

        with patch.object(QTreeWidget, 'dropEvent', native_drop):
            tree.dropEvent(Mock(**{'isAccepted.return_value': True}))
        self.assertIs(tree.currentItem(), moved)
        self.assertEqual(tree.selectedItems(), [moved])
        self.assertFalse(w.up.isEnabled())
        self.assertTrue(w.down.isEnabled())
        w.down.click()
        self.assertEqual(w.order(), ['#z', '#a'])

    def test_legacy_wrap_and_new_columns(self):
        order = ['#a', '#hide', '#z']
        for legacy in (True, False):
            settings.prefs[self.db.library_id] = {'order': order, 'wrap': legacy}
            self.assertEqual(settings.options(self.db), (order, {}))
            self.panel(self.db).save_settings()
            self.assertEqual(settings.options(self.db), (order, {'#a': False, '#z': True}))
        self.db.new_api.set_pref('edit_metadata_custom_columns_to_display', [])
        self.panel(self.db).save_settings()
        self.assertEqual(settings.options(self.db), (order, {'#a': False, '#z': True, '#hide': False}))

    def test_empty_library_and_independent_preferences(self):
        order = ['#a', '#hide', '#z']
        choices = {'#hide': True, '#a': False, '#z': True}
        settings.prefs[self.db.library_id] = {'order': order, 'wrap': {'#hide': True, '#z': 'false', '#a': 1}}
        self.assertEqual(settings.options(self.db), (order, {'#hide': True}))
        w = self.panel(self.db)
        w.save_settings()
        self.assertEqual(settings.options(self.db), (order, choices))
        other = self.enterContext(closing(LibraryDatabase(str(Path(self.folder) / 'b'))))
        w = self.panel(other)
        self.assertEqual(w.order(), [])
        self.assertFalse(any(b.isEnabled() for b in (w.up, w.down, w.reset)))
        w.save_settings()
        self.assertEqual(settings.options(other), ([], {}))
        self.assertEqual(settings.options(self.db), (order, choices))
        settings.prefs[other.library_id] = {'order': [None], 'wrap': 'false'}
        self.assertEqual(settings.options(other), ([], {}))


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(SettingsTests))
    raise SystemExit(not result.wasSuccessful())
