import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock

sys.dont_write_bytecode = True
from calibre.gui2 import Application
from calibre.db.legacy import LibraryDatabase
from calibre.ebooks.metadata.book.base import Metadata
from qt.core import QMainWindow, Qt

source = Path(__file__).parents[1] / 'src'
spec = importlib.util.spec_from_file_location('calibre_plugins.virtual_library_builder', source / '__init__.py', submodule_search_locations=[str(source)])
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
from calibre_plugins.virtual_library_builder import core, ui


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Application([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=Path(__file__).parents[2] / 'dist')
        self.db = LibraryDatabase(self.temporary.name)
        for title, tags, authors in [('甲', ['科幻', '歷史'], ['作者甲']), ('乙', ['科幻'], ['作者乙']), ('丙', ['歷史'], ['作者甲']), ('丁', ['a"b', 'a\\b', '=x'], ['作者乙'])]:
            mi = Metadata(title, authors)
            mi.tags = tags
            self.db.create_book_entry(mi)
        self.gui = QMainWindow()
        self.gui.current_db = self.db
        self.gui.library_view = SimpleNamespace(model=lambda: SimpleNamespace(refresh=Mock()))
        self.gui.virtual_libraries_changed = Mock()
        self.gui.apply_virtual_library = Mock()
        self.gui.rebuild_vl_tabs = Mock()
        def remove_vl(name, reapply=True):
            saved = dict(self.db.new_api.pref('virtual_libraries', {}))
            saved.pop(name, None)
            self.db.new_api.set_pref('virtual_libraries', saved)
        self.gui._remove_vl = Mock(side_effect=remove_vl)
        self.dialog = ui.BuilderDialog(self.gui)

    def tearDown(self):
        self.dialog.close()
        self.gui.close()
        self.db.close()
        self.temporary.cleanup()

    def test_conditions_and_escaping(self):
        for text, expected in [('科幻', 2), ('a"b', 1), ('a\\b', 1), ('=x', 1)]:
            self.assertEqual(len(self.db.new_api.search(core.condition('tags', 'text', 'eq', text))), expected)
        self.assertEqual(len(self.db.new_api.search(core.condition('tags', 'text', 'contains', '幻'))), 2)
        both = core.expression([core.condition('tags', 'text', 'eq', x) for x in ['科幻', '歷史']])
        self.assertEqual(len(self.db.new_api.search(both)), 1)
        self.assertEqual(len(self.db.new_api.search(both.replace(' and ', ' or '))), 3)

    def test_typed_validation(self):
        for datatype, value in [('int', '1.5'), ('float', 'nan'), ('datetime', '2026-02-31'), ('rating', '6'), ('bool', 'maybe')]:
            with self.assertRaises(ValueError):
                core.condition('x', datatype, 'eq', value)
        self.assertIn('formats', core.fields(self.db))
        self.assertEqual(len(self.db.new_api.search(core.condition('rating', 'rating', 'gt', '3'))), 0)
        self.assertEqual(core.condition('rating', 'rating', 'gt', '3'), 'rating:>3')
        self.assertEqual(core.condition('pubdate', 'datetime', 'lt', '2026-01-01'), 'pubdate:<2026-01-01')
        self.assertEqual(core.condition('#read', 'bool', 'eq', '否'), '#read:false')
        with self.assertRaises(ValueError):
            core.expression([])

    def test_batch_counts_conflicts_and_persistence(self):
        self.assertIn(('科幻', 2), core.batch_values(self.db, 'tags'))
        entries = [('書架', 'tags:"=科幻"')]
        rows = core.plan(self.db, entries)
        core.save(self.db, rows, {})
        expected = dict(self.db.new_api.pref('virtual_libraries', {}))
        self.assertEqual(core.plan(self.db, entries)[0][3], 'skip')
        self.assertEqual(core.plan(self.db, entries, 'rename')[0][0], '書架 (2)')
        self.assertEqual(core.plan(self.db, entries, 'update')[0][3], 'update')
        with self.assertRaises(ValueError):
            core.save(self.db, rows, {})
        self.db.close()
        self.db = LibraryDatabase(self.temporary.name)
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), expected)

    def test_invalid_names(self):
        for name in ['', '*x', 'x' * 41]:
            with self.assertRaises(ValueError):
                core.plan(self.db, [(name, 'tags:true')])
        with self.assertRaises(ValueError):
            core.plan(self.db, [('x', 'tags:true'), ('x', 'tags:false')])

    def set_single(self):
        d = self.dialog
        d.name.setText('科幻書架')
        d.conditions.cellWidget(0, 0).setCurrentIndex(d.conditions.cellWidget(0, 0).findData('tags'))
        d.conditions.cellWidget(0, 2).setText('科幻')
        d.preview()
        self.assertTrue(d.create.isEnabled())
        self.assertEqual(d.rows[0][2], 2)

    def test_preview_cancel_and_create(self):
        self.set_single()
        self.dialog.reject()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {})
        self.dialog.activate.setChecked(True)
        with patch.object(ui, 'question_dialog', return_value=True), patch.object(ui, 'info_dialog'):
            self.dialog.create_libraries()
        self.assertIn('科幻書架', self.db.new_api.pref('virtual_libraries', {}))
        self.gui.apply_virtual_library.assert_called_once_with('科幻書架')

    def test_stale_inputs_and_library(self):
        self.set_single()
        self.dialog.name.setText('changed')
        with patch.object(ui, 'question_dialog', return_value=True), patch.object(ui, 'info_dialog'):
            self.dialog.create_libraries()
        self.assertIn('changed', self.db.new_api.pref('virtual_libraries', {}))
        self.gui.current_db = None
        with self.assertRaises(ValueError):
            self.dialog.inputs()

    def test_batch_ui_filter_and_preview(self):
        d = self.dialog
        d.tabs.setCurrentIndex(1)
        d.filter.setText('科幻')
        d.check_values(True)
        d.preview()
        self.assertEqual(len(d.rows), 1)
        self.assertEqual(d.rows[0][2], 2)
        self.assertIn('科幻', d.rows[0][0])
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {})
        d.check_values(False)
        self.assertFalse(any(d.values.item(r, 0).checkState() == Qt.CheckState.Checked for r in range(d.values.rowCount())))

    def load_existing(self, name, search):
        self.db.new_api.set_pref('virtual_libraries', {name: search, '保留': 'tags:true'})
        self.dialog.refresh_libraries()
        for row in range(self.dialog.libraries.count()):
            if self.dialog.libraries.item(row).data(Qt.ItemDataRole.UserRole) == name:
                self.dialog.libraries.setCurrentRow(row)
                return

    def test_edit_existing_simple(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        d = self.dialog
        self.assertEqual(d.editing, '既有書庫')
        self.assertFalse(d.raw_mode)
        self.assertFalse(d.name.isReadOnly())
        self.assertEqual(d.conditions.cellWidget(0, 2).text(), '科幻')
        d.conditions.cellWidget(0, 2).setText('歷史')
        with patch.object(ui, 'question_dialog', return_value=True), patch.object(ui, 'info_dialog'):
            d.create_libraries()
        saved = self.db.new_api.pref('virtual_libraries', {})
        self.assertEqual(set(saved), {'既有書庫', '保留'})
        self.assertEqual(saved['保留'], 'tags:true')
        self.assertIn('歷史', saved['既有書庫'])

    def test_advanced_preserved_and_cancel(self):
        search = '(tags:"=科幻" or tags:"=歷史") and not authors:"=作者乙"'
        self.load_existing('進階', search)
        d = self.dialog
        self.assertTrue(d.raw_mode)
        self.assertEqual(d.raw.toPlainText(), search)
        d.preview()
        self.assertEqual(d.rows[0][1], search)
        d.raw.setPlainText('tags:"=歷史"')
        d.reject()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {})['進階'], search)

    def test_external_edit_does_not_get_overwritten(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        self.db.new_api.set_pref('virtual_libraries', {'既有書庫': 'tags:"=歷史"'})
        with patch.object(ui, 'error_dialog') as error:
            self.dialog.create_libraries()
        error.assert_called_once()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {})['既有書庫'], 'tags:"=歷史"')

    def test_discard_guard(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        d = self.dialog
        d.conditions.cellWidget(0, 2).setText('歷史')
        with patch.object(ui, 'question_dialog', return_value=False):
            d.libraries.setCurrentRow(0)
        self.assertEqual(d.editing, '既有書庫')
        self.assertEqual(d.libraries.currentItem().data(Qt.ItemDataRole.UserRole), '既有書庫')

    def test_expression_round_trip(self):
        for term in ['科幻', 'a"b', 'a\\b', '=x', 'a (and b)']:
            for op in ['eq', 'contains']:
                search = core.expression([core.condition('tags', 'text', op, term)])
                parsed = core.editable_conditions(search, core.fields(self.db))
                self.assertEqual(parsed, ([('tags', op, term)], False))
        self.assertIsNone(core.editable_conditions('tags:~科.*', core.fields(self.db)))

    def test_simple_advanced_edit_and_round_trip(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        d = self.dialog
        d.advanced.setChecked(True)
        self.assertTrue(d.raw_mode)
        self.assertIn('科幻', d.raw.toPlainText())
        d.raw.setPlainText('tags:"=歷史"')
        d.advanced.setChecked(False)
        self.assertFalse(d.raw_mode)
        self.assertEqual(d.conditions.cellWidget(0, 2).text(), '歷史')
        d.advanced.setChecked(True)
        d.raw.setPlainText('tags:"=歷史" and not authors:"=作者乙"')
        with patch.object(ui, 'question_dialog', return_value=True), patch.object(ui, 'info_dialog'):
            d.create_libraries()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {})['既有書庫'], 'tags:"=歷史" and not authors:"=作者乙"')

    def test_complex_advanced_cannot_be_dropped(self):
        search = '(tags:"=科幻" or tags:"=歷史") and not authors:"=作者乙"'
        self.load_existing('進階', search)
        with patch.object(ui, 'info_dialog') as info:
            self.dialog.advanced.setChecked(False)
        info.assert_called_once()
        self.assertTrue(self.dialog.raw_mode)
        self.assertTrue(self.dialog.advanced.isChecked())
        self.assertEqual(self.dialog.raw.toPlainText(), search)

    def test_new_advanced_does_not_overwrite_existing(self):
        d = self.dialog
        self.db.new_api.set_pref('virtual_libraries', {'已有': 'tags:"=科幻"'})
        d.advanced.setChecked(True)
        self.assertTrue(d.raw_mode)
        d.name.setText('已有')
        d.raw.setPlainText('tags:"=歷史"')
        with patch.object(ui, 'question_dialog') as confirm:
            d.create_libraries()
        confirm.assert_not_called()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {})['已有'], 'tags:"=科幻"')

    def test_delete_cancel_and_confirm(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        before = self.db.new_api.all_book_ids()
        with patch.object(ui, 'question_dialog', return_value=False):
            self.dialog.delete_library()
        self.assertIn('既有書庫', self.db.new_api.pref('virtual_libraries', {}))
        self.gui._remove_vl.assert_not_called()
        with patch.object(ui, 'question_dialog', return_value=True):
            self.dialog.delete_library()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {'保留': 'tags:true'})
        self.gui._remove_vl.assert_called_once_with('既有書庫', reapply=True)
        self.assertEqual(self.db.new_api.all_book_ids(), before)
        self.assertIsNone(self.dialog.editing)
        self.assertFalse(self.dialog.delete.isEnabled())

    def test_delete_rechecks_after_confirmation(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        def changed(*args, **kwargs):
            self.db.new_api.set_pref('virtual_libraries', {'既有書庫': 'tags:"=歷史"'})
            return True
        with patch.object(ui, 'question_dialog', side_effect=changed), patch.object(ui, 'error_dialog') as error:
            self.dialog.delete_library()
        error.assert_called_once()
        self.gui._remove_vl.assert_not_called()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {})['既有書庫'], 'tags:"=歷史"')

    def test_delete_disabled_for_new_and_batch(self):
        self.assertFalse(self.dialog.delete.isEnabled())
        self.load_existing('既有書庫', 'tags:"=科幻"')
        self.assertTrue(self.dialog.delete.isEnabled())
        self.dialog.toggle_batch()
        self.assertFalse(self.dialog.delete.isEnabled())
        self.dialog.delete_library()
        self.gui._remove_vl.assert_not_called()

    def test_invalid_advanced_does_not_write(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        d = self.dialog
        d.advanced.setChecked(True)
        d.raw.setPlainText('(')
        with patch.object(ui, 'error_dialog') as error:
            d.create_libraries()
        error.assert_called_once()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {})['既有書庫'], 'tags:"=科幻"')

    def test_order_move_preserves_draft_and_persists(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        d = self.dialog
        before = self.db.new_api.pref('virtual_libraries', {})
        d.conditions.cellWidget(0, 2).setText('未存草稿')
        old = core.ordered_names(self.db)
        row = d.libraries.currentRow()
        delta = -1 if row > 1 else 1
        d.move_library(delta)
        self.assertEqual(d.conditions.cellWidget(0, 2).text(), '未存草稿')
        self.assertEqual(d.editing, '既有書庫')
        self.assertNotEqual(core.ordered_names(self.db), old)
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), before)
        fresh = ui.BuilderDialog(self.gui)
        self.assertEqual([fresh.libraries.item(i).text() for i in range(1, fresh.libraries.count())], core.ordered_names(self.db))
        fresh.close()
        self.gui.rebuild_vl_tabs.assert_called_once()

    def test_order_boundaries_and_stale(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        names = core.ordered_names(self.db)
        core.save_order(self.db, names, names)
        self.dialog.libraries.blockSignals(True)
        self.dialog.libraries.setCurrentRow(1)
        self.dialog.libraries.blockSignals(False)
        self.dialog.move_library(-1)
        self.assertEqual(core.ordered_names(self.db), names)
        self.db.new_api.set_pref('virt_libs_order', ['', *reversed(names)])
        with patch.object(ui, 'error_dialog') as error:
            self.dialog.move_library(1)
        error.assert_called_once()

    def test_rename_keeps_order_hidden_and_other_library(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        self.db.new_api.set_pref('virt_libs_order', ['', '既有書庫', '保留'])
        self.db.new_api.set_pref('virt_libs_hidden', ['既有書庫'])
        self.db.new_api.set_pref('virtual_lib_on_startup', '既有書庫')
        self.dialog.name.setText('新名稱')
        with patch.object(ui, 'question_dialog', return_value=True), patch.object(ui, 'info_dialog'):
            self.dialog.create_libraries()
        saved = self.db.new_api.pref('virtual_libraries', {})
        self.assertEqual(set(saved), {'新名稱', '保留'})
        self.assertEqual(self.db.new_api.pref('virt_libs_order'), ['', '新名稱', '保留'])
        self.assertEqual(self.db.new_api.pref('virt_libs_hidden'), ['新名稱'])
        self.assertEqual(self.db.new_api.pref('virtual_lib_on_startup'), '新名稱')
        self.gui.virtual_libraries_changed.assert_called_once_with(renamed=(('既有書庫', '新名稱'),))

    def test_rename_collision_and_cancel(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        before = dict(self.db.new_api.pref('virtual_libraries', {}))
        self.dialog.name.setText('保留')
        with patch.object(ui, 'error_dialog') as error:
            self.dialog.create_libraries()
        error.assert_called_once()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), before)
        self.dialog.name.setText('新名稱')
        self.dialog.reject()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), before)

    def test_helper_relative_date_and_comparison(self):
        term = core.advanced_condition('timestamp', 'datetime', 'recent_days', '30')
        self.assertEqual(term, 'date:>30_daysago')
        self.assertEqual(len(self.db.new_api.search(term)), 4)
        self.assertEqual(len(self.db.new_api.search(core.advanced_condition('timestamp', 'datetime', 'older_days', '30'))), 0)
        self.assertEqual(len(self.db.new_api.search(core.advanced_condition('timestamp', 'datetime', 'today', ''))), 4)
        self.assertEqual(len(self.db.new_api.search(core.advanced_condition('rating', 'rating', 'ge', '3'))), 0)
        with self.assertRaises(ValueError):
            core.advanced_condition('timestamp', 'datetime', 'recent_days', '-1')
        with self.assertRaises(Exception):
            core.advanced_condition('tags', 'text', 'regex', '[')

    def test_helper_replaces_expression_without_saving(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        d = self.dialog
        d.advanced.setChecked(True)
        d.raw.setPlainText('tags:"=科幻"')
        h = QueryHelper(d)
        field, op, value = [h.table.cellWidget(0, i) for i in range(3)]
        field.setCurrentIndex(field.findData('tags'))
        value.setText('歷史')
        h.apply_expression()
        self.assertEqual(d.raw.toPlainText(), h.generated())
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {})
        h.close()
        before = d.raw.toPlainText()
        h = QueryHelper(d)
        h.reject()
        self.assertEqual(d.raw.toPlainText(), before)
        h.close()
        self.assertEqual(core.combine_search('tags:true', 'authors:true', 'or'), '(tags:true) or (authors:true)')
        self.assertEqual(core.combine_search('old', 'tags:true', 'replace'), 'tags:true')

    def test_mode_switch_keeps_window_and_editor_geometry(self):
        d = self.dialog
        d.name.setText('版面測試')
        d.conditions.cellWidget(0, 2).setText('科幻')
        d.show()
        self.app.processEvents()
        size = d.size()
        editor_rect = d.editor_stack.geometry()
        list_rect = d.libraries.geometry()
        bottom = d.batch_toggle.geometry()
        for advanced in (True, False, True, False):
            d.advanced.setChecked(advanced)
            self.app.processEvents()
            self.assertEqual(d.size(), size)
            self.assertEqual(d.editor_stack.geometry(), editor_rect)
            self.assertEqual(d.libraries.geometry(), list_rect)
            self.assertEqual(d.batch_toggle.geometry(), bottom)
        d.resize(d.width(), d.height() + 100)
        self.app.processEvents()
        self.assertGreater(d.height(), size.height())
        self.assertGreater(d.editor_stack.height(), editor_rect.height())

    def test_builder_filter_preview_and_saved_library_share_exact_expression(self):
        rows = [('(', '', 'and'), ('tags', '科幻', 'and'), ('authors', '作者甲', 'and'), (')', '', 'and'), ('(', '', 'or'), ('tags', '歷史', 'and'), (')', '', 'and')]
        def fill(table):
            table.setRowCount(0)
            for row, (key, value, join) in enumerate(rows):
                table.add_row()
                field = table.cellWidget(row, 0)
                field.setCurrentIndex(field.findData(key))
                table.cellWidget(row, 2).setText(value)
                table.cellWidget(row, 3).setCurrentIndex(1 if join == 'or' else 0)
        d = self.dialog
        d.name.setText('主畫面群組')
        fill(d.conditions)
        f = self.filter_fixture()
        fill(f.table)
        expected = '((tags:"=科幻") and (authors:"=作者甲")) or ((tags:"=歷史"))'
        self.assertEqual(d.form_search.toPlainText(), expected)
        self.assertEqual(f.output.toPlainText(), expected)
        self.assertTrue(d.preview())
        self.assertEqual(d.preview_input[0][0][1], expected)
        f.apply_expression()
        self.assertEqual(self.gui.search.text, expected)
        d.create_libraries()
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', return_value=('篩選器群組', True)):
            f.create_library()
        saved = self.db.new_api.pref('virtual_libraries', {})
        self.assertEqual(saved['主畫面群組'], expected)
        self.assertEqual(saved['篩選器群組'], expected)
        self.assertEqual(len(self.db.new_api.search(expected)), 2)
        f.close()
        reopened = ui.BuilderDialog(self.gui)
        for row in range(reopened.libraries.count()):
            if reopened.libraries.item(row).data(Qt.ItemDataRole.UserRole) == '主畫面群組':
                reopened.libraries.setCurrentRow(row)
        self.assertEqual(reopened.inputs()[0][0][1], expected)
        reopened.close()

    def test_quick_find_opens_condition_filter_then_closes(self):
        from calibre_plugins.virtual_library_builder.quick_find import QuickFind
        self.gui.search = SimpleNamespace(currentText=lambda: 'tags:true', set_search_string=Mock())
        self.gui.current_view = lambda: self.gui.library_view
        action = SimpleNamespace(gui=self.gui)
        action.show_filter = lambda: ui.BuilderAction.show_filter(action)
        self.gui.iactions = {'Virtual Library Builder': action}
        d = QuickFind(self.gui)
        d.show()
        self.app.processEvents()
        d.filter_button.click()
        self.assertFalse(d.isVisible())
        self.assertTrue(action.search_filter_dialog.isVisible())
        self.assertFalse(action.search_filter_dialog.isModal())
        self.gui.search.set_search_string.assert_not_called()
        action.search_filter_dialog.close()
        d.show()
        d.filter_button.click()
        self.assertFalse(d.isVisible())
        self.assertTrue(action.search_filter_dialog.isVisible())
        action.search_filter_dialog.close()
        d.close()

    def test_quick_find_filter_failure_keeps_quick_find_open(self):
        from calibre_plugins.virtual_library_builder.quick_find import QuickFind
        action = SimpleNamespace(show_filter=Mock(side_effect=RuntimeError('測試開啟失敗')))
        self.gui.iactions = {'Virtual Library Builder': action}
        d = QuickFind(self.gui)
        d.show()
        with patch('calibre_plugins.virtual_library_builder.quick_find.error_dialog') as error:
            d.filter_button.click()
            error.assert_called_once()
        self.assertTrue(d.isVisible())
        d.close()

    def test_explicit_group_rows_generate_regenerate_and_restore(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        d = self.filter_fixture()
        rows = [('(', '', 'and'), ('tags', '科幻', 'and'), ('authors', '作者甲', 'and'), (')', '', 'and'), ('(', '', 'or'), ('tags', '歷史', 'and'), (')', '', 'and')]
        for row, (key, value, join) in enumerate(rows):
            if row:
                d.table.add_row()
            field = d.table.cellWidget(row, 0)
            self.assertGreaterEqual(field.findData(key), 0)
            field.setCurrentIndex(field.findData(key))
            d.table.cellWidget(row, 2).setText(value)
            d.table.cellWidget(row, 3).setCurrentIndex(1 if join == 'or' else 0)
        expected = '((tags:"=科幻") and (authors:"=作者甲")) or ((tags:"=歷史"))'
        self.assertEqual(d.output.toPlainText(), expected)
        self.assertFalse(d.table.cellWidget(0, 1).isEnabled())
        self.assertFalse(d.table.cellWidget(0, 2).isEnabled())
        d.output.setPlainText('tags:true')
        d.regenerate_button.click()
        self.assertEqual(d.output.toPlainText(), expected)
        d.apply_expression()
        self.assertEqual(len(self.db.new_api.search(self.gui.search.text)), 2)
        d.close()
        reopened = QueryHelper(gui=self.gui)
        self.assertEqual([reopened.table.cellWidget(row, 0).currentData() for row in range(reopened.table.rowCount())], [row[0] for row in rows])
        reopened.regenerate_button.click()
        self.assertEqual(reopened.output.toPlainText(), expected)
        reopened.close()

    def test_explicit_groups_reject_unbalanced_and_empty_groups(self):
        for terms in [['('], [')'], ['(', ')'], ['tags:true', ')'], ['(', 'tags:true']]:
            with self.subTest(terms=terms), self.assertRaises(ValueError):
                core.explicit_expression(terms, ['and'] * len(terms))
        result = core.explicit_expression(['(', '(', 'tags:true', ')', ')', 'authors:true'], ['and'] * 5 + ['or'])
        self.assertEqual(result, '(((tags:true))) or (authors:true)')

    def test_conditions_remain_flat_without_automatic_field_groups(self):
        d = self.filter_fixture()
        d.table.add_row()
        d.table.cellWidget(1, 2).setText('歷史')
        expected = '(tags:"=科幻") and (tags:"=歷史")'
        self.assertEqual(d.output.toPlainText(), expected)
        d.regenerate_button.click()
        self.assertEqual(d.output.toPlainText(), expected)
        d.close()
        self.assertIsNone(core.editable_rows('((tags:"=科幻") or (tags:"=歷史")) and (authors:"=作者乙")', self.dialog.metadata))

    def test_uniform_row_joins_are_flat_and_reloadable(self):
        d = self.dialog
        d.name.setText('混合條件')
        for row, value in enumerate(['科幻', '歷史', '作者乙']):
            if row:
                d.add_condition()
            field = d.conditions.cellWidget(row, 0)
            field.setCurrentIndex(field.findData('authors' if row == 2 else 'tags'))
            d.conditions.cellWidget(row, 2).setText(value)
        d.conditions.cellWidget(1, 3).setCurrentIndex(0)
        search = d.inputs()[0][0][1]
        self.assertEqual(len(self.db.new_api.search(search)), 0)
        rows = core.editable_rows(search, d.metadata)
        self.assertEqual([row[3] for row in rows], ['and', 'and', 'and'])
        d.populate_conditions(rows)
        self.assertEqual(d.inputs()[0][0][1], search)
        self.assertFalse(d.conditions.cellWidget(0, 3).isEnabled())

    def test_main_form_has_relative_dates(self):
        d = self.dialog
        d.name.setText('最近加入')
        field, op, value = [d.conditions.cellWidget(0, col) for col in range(3)]
        field.setCurrentIndex(field.findData('timestamp'))
        op.setCurrentIndex(op.findData('recent_days'))
        value.setText('30')
        self.assertEqual(len(self.db.new_api.search(d.inputs()[0][0][1])), 4)
        parsed = core.editable_rows(d.inputs()[0][0][1], d.metadata)
        self.assertEqual(parsed[0][:3], ('timestamp', 'recent_days', '30'))

    def test_edit_save_has_no_redundant_confirmation(self):
        self.load_existing('既有書庫', 'tags:"=科幻"')
        self.dialog.conditions.cellWidget(0, 2).setText('歷史')
        with patch.object(ui, 'question_dialog') as question, patch.object(ui, 'info_dialog') as info:
            self.dialog.create_libraries()
        question.assert_not_called()
        info.assert_not_called()
        self.assertIn('歷史', self.db.new_api.pref('virtual_libraries', {})['既有書庫'])

    def test_full_operator_rows_round_trip(self):
        for field, datatype, op, value in [('tags', 'text', 'ne', '科幻'), ('tags', 'text', 'not_contains', '幻'), ('tags', 'text', 'regex', '科.*'), ('rating', 'rating', 'ge', '3'), ('rating', 'rating', 'le', '4')]:
            term = core.advanced_condition(field, datatype, op, value)
            parsed = core.editable_rows(core.row_expression([term], ['and']), self.dialog.metadata)
            self.assertEqual(parsed, [(field, op, value, 'and')])

    def filter_fixture(self, search=''):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        self.gui.search = SimpleNamespace(text=search)
        self.gui.search.currentText = lambda: self.gui.search.text
        self.gui.search.set_search_string = Mock(side_effect=lambda text: setattr(self.gui.search, 'text', text))
        dialog = QueryHelper(gui=self.gui)
        dialog.table.cellWidget(0, 2).setText('科幻')
        return dialog

    def test_manual_expression_drives_search_and_survives_reopen(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        d = self.filter_fixture()
        self.assertFalse(d.output.isReadOnly())
        edited = 'tags:"=歷史" and not tags:"=科幻"'
        d.output.setPlainText(edited)
        d.apply_expression()
        self.assertEqual(self.gui.search.text, edited)
        self.assertEqual(len(self.db.new_api.search(edited)), 1)
        d.close()
        reopened = QueryHelper(gui=self.gui)
        self.assertEqual(reopened.output.toPlainText(), edited)
        reopened.apply_expression()
        self.assertEqual(self.gui.search.text, edited)
        reopened.close()

    def test_manual_expression_drives_created_library(self):
        d = self.filter_fixture()
        edited = 'tags:"=歷史" and not tags:"=科幻"'
        d.output.setPlainText(edited)
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', return_value=('手動搜尋書庫', True)):
            d.create_library()
        saved = self.db.new_api.pref('virtual_libraries', {})['手動搜尋書庫']
        self.assertEqual(self.db.new_api.search(saved), self.db.new_api.search(edited))
        self.assertEqual(len(self.db.new_api.search(saved)), 1)
        d.close()

    def test_menu_changes_preserve_manual_expression_until_regenerated(self):
        d = self.filter_fixture()
        edited = 'tags:"=歷史"'
        d.output.setPlainText(edited)
        d.table.cellWidget(0, 2).setText('不存在的標籤')
        self.assertEqual(d.output.toPlainText(), edited)
        d.regenerate_button.click()
        self.assertIn('不存在的標籤', d.output.toPlainText())
        d.output.setPlainText(edited)
        d.clear_conditions()
        self.assertEqual(d.output.toPlainText(), '')
        self.assertFalse(d.apply_button.isEnabled())
        d.close()

    def test_invalid_manual_expression_does_not_search_or_create(self):
        d = self.filter_fixture()
        d.output.setPlainText('(')
        with patch('calibre_plugins.virtual_library_builder.query_helper.error_dialog') as error:
            d.apply_expression()
            error.assert_called_once()
        self.gui.search.set_search_string.assert_not_called()
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText') as name, patch('calibre_plugins.virtual_library_builder.query_helper.error_dialog') as error:
            d.create_library()
            name.assert_not_called()
            error.assert_called_once()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {})
        d.close()

    def test_manual_expression_works_with_incomplete_menu_conditions(self):
        d = self.filter_fixture()
        d.output.setPlainText('tags:"=歷史"')
        d.table.cellWidget(0, 2).clear()
        self.assertEqual(d.output.toPlainText(), 'tags:"=歷史"')
        self.assertTrue(d.apply_button.isEnabled())
        d.apply_expression()
        self.assertEqual(self.gui.search.text, 'tags:"=歷史"')
        d.close()

    def test_manual_expression_returned_to_library_editor(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        editor = self.dialog
        editor.advanced.setChecked(True)
        helper = QueryHelper(editor)
        edited = 'tags:"=歷史" and not tags:"=科幻"'
        helper.output.setPlainText(edited)
        helper.apply_expression()
        self.assertEqual(editor.raw.toPlainText(), edited)
        helper.close()

    def test_search_filter_applies_without_writing_libraries(self):
        dialog = self.filter_fixture('authors:"=作者甲"')
        dialog.apply_expression()
        self.assertEqual(self.gui.search.text, dialog.generated())
        self.gui.search.set_search_string.assert_called_once()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {})
        dialog.close()

    def test_search_filter_cancel_and_replace(self):
        dialog = self.filter_fixture('tags:"=歷史"')
        dialog.reject()
        self.assertEqual(self.gui.search.text, 'tags:"=歷史"')
        self.gui.search.set_search_string.assert_not_called()
        dialog = self.filter_fixture('tags:"=歷史"')
        dialog.apply_expression()
        self.assertNotIn('歷史', self.gui.search.text)
        self.assertEqual(len(self.db.new_api.search(self.gui.search.text)), 2)
        dialog.close()

    def test_search_filter_stale_search_and_library(self):
        dialog = self.filter_fixture('tags:true')
        self.gui.search.text = 'tags:false'
        with patch('calibre_plugins.virtual_library_builder.query_helper.error_dialog') as error:
            dialog.apply_expression()
        error.assert_called_once()
        self.gui.search.set_search_string.assert_not_called()
        self.gui.current_db = None
        with patch('calibre_plugins.virtual_library_builder.query_helper.error_dialog') as error:
            dialog.apply_expression()
        error.assert_called_once()
        self.gui.search.set_search_string.assert_not_called()
        dialog.close()

    def test_filter_stays_open_and_reapplies_without_stacking(self):
        d = self.filter_fixture('authors:"=作者甲"')
        d.show()
        d.apply_expression()
        self.assertTrue(d.isVisible())
        self.assertIn('科幻', self.gui.search.text)
        d.table.cellWidget(0, 2).setText('歷史')
        d.apply_expression()
        self.assertTrue(d.isVisible())
        self.assertNotIn('科幻', self.gui.search.text)
        self.assertIn('歷史', self.gui.search.text)
        self.assertEqual(self.gui.search.text.count('authors:'), 0)
        d.close()

    def test_filter_reopens_last_conditions_and_original_base(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        d = self.filter_fixture('authors:"=作者甲"')
        d.table.add_row()
        d.table.cellWidget(1, 2).setText('歷史')
        d.table.cellWidget(1, 3).setCurrentIndex(1)
        d.apply_expression()
        last = self.gui.search.text
        d.close()
        self.gui.search.set_search_string.reset_mock()
        reopened = QueryHelper(gui=self.gui)
        self.assertEqual(reopened.table.rowCount(), 2)
        self.assertEqual(reopened.table.cellWidget(0, 2).text(), '科幻')
        self.assertEqual(reopened.table.cellWidget(1, 3).currentData(), 'or')
        self.assertFalse(hasattr(reopened, 'join'))
        self.gui.search.set_search_string.assert_not_called()
        reopened.apply_expression()
        self.assertEqual(self.gui.search.text, last)
        reopened.close()

    def test_filter_restores_draft_and_uses_changed_search_as_base(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        d = self.filter_fixture('tags:true')
        d.table.cellWidget(0, 2).setText('草稿')
        d.reject()
        self.gui.search.text = 'authors:true'
        reopened = QueryHelper(gui=self.gui)
        self.assertEqual(reopened.table.cellWidget(0, 2).text(), '草稿')
        self.assertEqual(reopened.original_search, 'authors:true')
        self.gui.search.set_search_string.assert_not_called()
        reopened.close()

    def test_filter_is_nonmodal_and_main_window_usable(self):
        d = self.filter_fixture()
        self.gui.show()
        d.show()
        self.app.processEvents()
        self.assertFalse(d.isModal())
        self.assertEqual(d.windowModality(), Qt.WindowModality.NonModal)
        self.assertIsNone(self.app.activeModalWidget())
        self.assertTrue(self.gui.isEnabled())
        d.close()

    def test_filter_new_session_ignores_persistent_legacy_state(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        d = self.filter_fixture()
        d.table.cellWidget(0, 2).setText('舊條件')
        d.close()
        self.db.new_api.set_pref('library_builder_filter_state', {'rows': [['tags', 'eq', '舊版永久條件', 'and']]})
        del self.gui._library_builder_filter_states
        reopened = QueryHelper(gui=self.gui)
        self.assertEqual(reopened.table.rowCount(), 1)
        self.assertEqual(reopened.table.cellWidget(0, 2).text(), '')
        reopened.close()

    def test_clear_conditions_restores_base_and_clears_reopened_rows(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        d = self.filter_fixture('authors:true')
        d.show()
        d.apply_expression()
        d.clear_button.click()
        self.assertTrue(d.isVisible())
        self.assertEqual(self.gui.search.text, 'authors:true')
        self.assertEqual(d.table.rowCount(), 1)
        self.assertEqual(d.table.cellWidget(0, 2).text(), '')
        self.assertFalse(d.apply_button.isEnabled())
        d.close()
        reopened = QueryHelper(gui=self.gui)
        self.assertEqual(reopened.table.cellWidget(0, 2).text(), '')
        reopened.close()

    def test_clear_conditions_preserves_external_search(self):
        d = self.filter_fixture('authors:true')
        d.apply_expression()
        self.gui.search.text = 'title:"手動搜尋"'
        self.gui.search.set_search_string.reset_mock()
        d.clear_conditions()
        self.gui.search.set_search_string.assert_not_called()
        self.assertEqual(self.gui.search.text, 'title:"手動搜尋"')
        self.assertEqual(d.original_search, 'title:"手動搜尋"')
        d.close()

    def test_create_library_from_filter_keeps_window_and_search(self):
        d = self.filter_fixture('authors:"=作者甲"')
        d.show()
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', return_value=('篩選書庫', True)):
            d.create_library_button.click()
        saved = self.db.new_api.pref('virtual_libraries', {})
        self.assertEqual(saved['篩選書庫'], d.generated())
        self.assertEqual(self.gui.search.text, 'authors:"=作者甲"')
        self.assertTrue(d.isVisible())
        self.gui.virtual_libraries_changed.assert_called_once()
        d.close()

    def test_create_library_name_cancel_invalid_and_collision(self):
        d = self.filter_fixture()
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', return_value=('', False)):
            d.create_library()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {})
        for name in ['', '*x', 'x' * 41]:
            with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', return_value=(name, True)), patch('calibre_plugins.virtual_library_builder.query_helper.error_dialog') as error:
                d.create_library()
            error.assert_called_once()
        self.db.new_api.set_pref('virtual_libraries', {'既有': 'tags:true'})
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', return_value=('既有', True)), patch('calibre_plugins.virtual_library_builder.query_helper.error_dialog') as error:
            d.create_library()
        error.assert_called_once()
        self.assertEqual(self.db.new_api.pref('virtual_libraries', {}), {'既有': 'tags:true'})
        d.close()

    def test_create_library_preserves_current_scope_and_rechecks(self):
        d = self.filter_fixture()
        self.db.data.set_base_restriction('authors:"=作者甲"')
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', return_value=('範圍書庫', True)):
            d.create_library()
        self.assertEqual(len(self.db.new_api.search(self.db.new_api.pref('virtual_libraries', {})['範圍書庫'])), 1)
        def switch_scope(*args):
            self.db.data.set_base_restriction('tags:false')
            return ('不應建立', True)
        with patch('calibre_plugins.virtual_library_builder.query_helper.QInputDialog.getText', side_effect=switch_scope), patch('calibre_plugins.virtual_library_builder.query_helper.error_dialog') as error:
            d.create_library()
        error.assert_called_once()
        self.assertNotIn('不應建立', self.db.new_api.pref('virtual_libraries', {}))
        d.close()

    def test_quick_find_common_and_specific_fields(self):
        from calibre_plugins.virtual_library_builder.quick_find import find_fields, quick_query
        fields = find_fields(self.db)
        self.assertEqual(len(self.db.new_api.search(quick_query(fields, '*', '作者甲'))), 2)
        self.assertEqual(len(self.db.new_api.search(quick_query(fields, 'title', '甲', True))), 1)
        self.assertEqual(len(self.db.new_api.search(quick_query(fields, 'tags', '幻'))), 2)
        self.assertEqual(quick_query(fields, '*', ''), '')
        self.assertEqual(quick_query(fields, '*', '   '), '')
        with self.assertRaises(ValueError):
            quick_query(fields, '#missing', '文字')

    def test_quick_find_all_includes_tags_and_comments(self):
        from calibre_plugins.virtual_library_builder.quick_find import find_fields, quick_query
        fields = find_fields(self.db)
        self.assertEqual(len(self.db.new_api.search(quick_query(fields, '*', '科幻'))), 2)
        book_id = min(self.db.new_api.all_book_ids())
        self.db.new_api.set_field('comments', {book_id: '獨有註記 PUBU a.b'})
        self.assertEqual(self.db.new_api.search(quick_query(fields, '*', 'PUBU a.b')), {book_id})
        self.assertEqual(self.db.new_api.search(quick_query(fields, 'title', 'PUBU a.b')), set())

    def test_quick_find_all_includes_custom_source(self):
        from calibre_plugins.virtual_library_builder.quick_find import find_fields, quick_query
        self.db.create_custom_column('from', '來源', 'text', False)
        self.db.close()
        self.db = LibraryDatabase(self.temporary.name)
        self.gui.current_db = self.db
        book_id = min(self.db.new_api.all_book_ids())
        self.db.new_api.set_field('#from', {book_id: 'PUBU'})
        fields = find_fields(self.db)
        self.assertEqual(self.db.new_api.search(quick_query(fields, '*', 'pubu')), {book_id})
        self.assertEqual(self.db.new_api.search(quick_query(fields, '*', 'PUB', True)), set())
        self.assertEqual(self.db.new_api.search(quick_query(fields, '#from', 'PUBU', True)), {book_id})

    def test_quick_find_isbn(self):
        from calibre_plugins.virtual_library_builder.quick_find import find_fields, quick_query
        book_id = min(self.db.new_api.all_book_ids())
        self.db.new_api.set_field('identifiers', {book_id: {'isbn': '9780306406157'}})
        fields = find_fields(self.db)
        for field, text, exact in [('isbn', '978-0-306-40615-7', True), ('*', '978-0-306-40615-7', True), ('isbn', '9780306', False)]:
            self.assertEqual(self.db.new_api.search(quick_query(fields, field, text, exact)), {book_id})
        with self.assertRaises(ValueError):
            quick_query(fields, 'isbn', 'not-isbn')

    def test_quick_find_actual_translator_column(self):
        from calibre_plugins.virtual_library_builder.quick_find import find_fields, quick_query
        self.db.create_custom_column('translate', '翻譯者', 'text', False)
        self.db.close()
        self.db = LibraryDatabase(self.temporary.name)
        self.gui.current_db = self.db
        book_id = min(self.db.new_api.all_book_ids())
        self.db.new_api.set_field('#translate', {book_id: '譯者甲'})
        fields = find_fields(self.db)
        self.assertIn('#translate', fields)
        for field in ('*', '#translate'):
            self.assertEqual(self.db.new_api.search(quick_query(fields, field, '譯者甲')), {book_id})

    def test_quick_find_empty_search_clears_filter(self):
        from calibre_plugins.virtual_library_builder.quick_find import QuickFind
        self.gui.search = SimpleNamespace(set_search_string=Mock())
        d = QuickFind(self.gui)
        self.assertEqual(d.field.currentData(), '*')
        self.assertEqual(d.field.currentText(), '全部欄位')
        d.text.setText('科幻')
        d.search()
        d.text.clear()
        self.assertEqual(self.gui.search.set_search_string.call_count, 1)
        with patch('calibre_plugins.virtual_library_builder.quick_find.error_dialog') as error:
            d.search()
            error.assert_not_called()
        self.gui.search.set_search_string.assert_called_with('')
        self.assertEqual(self.db.new_api.search(''), self.db.new_api.all_book_ids())
        self.gui.apply_virtual_library.assert_not_called()
        d.close()

    def test_quick_find_window_search_and_stale_library(self):
        from calibre_plugins.virtual_library_builder.quick_find import QuickFind
        self.gui.search = SimpleNamespace(set_search_string=Mock())
        d = QuickFind(self.gui)
        d.show()
        self.app.processEvents()
        self.assertFalse(d.isModal())
        d.text.setText('科幻')
        d.field.setCurrentIndex(d.field.findData('tags'))
        d.search()
        self.gui.search.set_search_string.assert_called_once()
        self.assertTrue(d.isVisible())
        self.gui.search.set_search_string.reset_mock()
        self.gui.current_db = None
        with patch('calibre_plugins.virtual_library_builder.quick_find.error_dialog') as error:
            d.search()
        error.assert_called_once()
        self.gui.search.set_search_string.assert_not_called()
        d.close()


if __name__ == '__main__':
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    raise SystemExit(not result.wasSuccessful())
