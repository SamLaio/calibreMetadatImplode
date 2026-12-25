import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
from calibre.constants import numeric_version
from calibre.utils.config import config_dir
if (ROOT / 'dist').resolve() not in Path(config_dir).resolve().parents:
    raise SystemExit('請使用 dist 下的獨立設定目錄。')
from calibre.customize.zipplugin import loader
from calibre.gui2 import Application
from calibre.db.legacy import LibraryDatabase
from calibre.ebooks.metadata.book.base import Metadata
from qt.core import QApplication, QAction, QMainWindow
ARCHIVE = Path(os.environ.get('HC_TEST_ARCHIVE', str(ROOT / 'dist/Hardcover Sync-zh_TW-release.zip')))
EXPECTED = tuple(map(int, os.environ.get('HC_EXPECTED_VERSION', '0.4.0.5').split('.')))
plugin_class = loader.load(str(ARCHIVE))
from calibre_plugins.hardcover_sync import _version, book_details, config as cfg, ui
from calibre_plugins.hardcover_sync.hcl_graphql import client
from calibre_plugins.hardcover_sync.cull_isbn import isbn_lookup as lookup, isbn_select_dialog as select
from calibre_plugins.hardcover_sync.cull_isbn.isbn_scan import FoundIsbn


class CompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or Application([])
        assert numeric_version >= (7, 7, 0), numeric_version

    def setUp(self):
        self.block = patch('socket.socket.connect', side_effect=AssertionError('禁止實際連網'))
        self.block.start()
        self.plugin = plugin_class(str(ARCHIVE))

    def tearDown(self):
        self.block.stop()

    def column_library(self):
        folder = tempfile.TemporaryDirectory(dir=config_dir)
        self.addCleanup(folder.cleanup)
        db = LibraryDatabase(folder.name)
        self.addCleanup(db.close)
        return SimpleNamespace(current_db=db, library_view=Mock())

    columns = (
        (ui.ensure_hardcover_lists_column, 'hardcover_lists', 'Hardcover Lists'),
        (ui.ensure_hc_rating_column, 'hc_rating', 'Rating'),
        (ui.ensure_hc_review_column, 'review', 'Review'),
        (ui.ensure_hc_status_column, 'hc_status', 'Status'),
        (ui.ensure_hc_notes_column, 'hc_notes', 'Notes'),
        (ui.ensure_hc_quotes_column, 'hc_quotes', 'Quotes'),
    )

    def test_default_column_names(self):
        gui = self.column_library()
        db = gui.current_db.new_api
        with patch.dict(os.environ, CALIBRE_OVERRIDE_LANG='zh_TW'):
            for ensure, label, name in self.columns:
                with self.subTest(label=label):
                    self.assertTrue(ensure(gui))
                    self.assertFalse(ensure(gui))
                    self.assertEqual(list(db.backend.execute(
                        'SELECT name FROM custom_columns WHERE label=?', (label,))), [(name,)])
        self.assertIsNone(db.pref('hardcover_sync_translated_columns'))

    def test_single_editor_after_upgrade(self):
        from calibre.gui2.metadata.single import MetadataSingleDialog

        with tempfile.TemporaryDirectory(dir=config_dir) as folder:
            with closing(LibraryDatabase(folder)) as db, patch.dict(os.environ, CALIBRE_OVERRIDE_LANG='en'):
                gui = SimpleNamespace(current_db=db, library_view=Mock())
                for ensure, _, _ in self.columns:
                    ensure(gui)
                ids = [db.create_book_entry(Metadata(title, ['作者'])) for title in ('舊提示', '書單', '空白')]
            with closing(LibraryDatabase(folder)) as db:
                gui.current_db = db
                cache = db.new_api
                key = book_details.COLUMN_KEY
                cache.set_field(key, {ids[0]: 'No Hardcover identifier', ids[1]: '我的書單'})
                cache.set_field('#hc_status', {ids[1]: 'Currently Reading'})
                action = SimpleNamespace(gui=gui, _run_without_selection_updates=lambda cb: cb(),
                                         _refresh_books_in_ui=Mock(), _refresh_tag_browser=Mock(),
                                         _schedule_list_update=Mock())
                names = {name for _, _, name in self.columns}
                tables = ('SELECT * FROM custom_columns ORDER BY id', 'SELECT * FROM preferences ORDER BY id')
                before = [list(cache.backend.execute(query)) for query in tables]
                with patch.dict(os.environ, CALIBRE_OVERRIDE_LANG='zh_TW'), patch(
                    'calibre.gui2.dialogs.confirm_delete.confirm') as confirm:
                    ui.HardcoverSyncAction._setup_book_details(action)
                    confirm.assert_not_called()
                self.assertEqual([list(cache.backend.execute(query)) for query in tables], before)
                self.assertEqual([cache.field_for(key, i) for i in ids],
                                 [('No Hardcover identifier',), ('我的書單',), ()])
                self.assertEqual(cache.field_for('#hc_status', ids[1]), 'Currently Reading')
                self.assertEqual(book_details.calibre_status_to_hardcover('Currently Reading'), 2)
                editor = MetadataSingleDialog(db)
                try:
                    self.assertEqual({w.col_metadata['name'] for w in editor.custom_metadata_widgets}, names)
                    self.assertEqual(cache.field_metadata[key]['name'], 'Hardcover Lists')
                finally:
                    editor.close()
                mark = ui.HardcoverSyncAction._mark_books_without_identifier
                self.assertEqual(mark(action, cache, [ids[0], ids[2]]), [ids[2]])
                self.assertEqual(mark(action, cache, [ids[2]]), [])
                value = cache.field_for(key, ids[2])
                self.assertEqual(value, ('No Hardcover identifier',))
                self.assertTrue(ui.is_stale_lists_column_value(value))
                self.assertEqual(ui.HardcoverSyncAction._current_list_names(value), set())
                client = ui.HardcoverListsClient('qa-token')
                with patch.object(client, 'resolve_book_id', return_value=None):
                    self.assertEqual(client.lists_for_book({}), ('No Hardcover identifier', None))

    def test_custom_titles_conflicts_and_legacy_lists(self):
        gui = self.column_library()
        db = gui.current_db.new_api
        db.create_custom_column('hardcover_lists', 'Hardcover Lists', 'text', False)
        db.create_custom_column('hc_rating', 'rating', 'rating', False)
        db.create_custom_column('review', 'Review ', 'comments', False)
        db.create_custom_column('hc_notes', '筆記', 'comments', False)
        db.create_custom_column('other', 'Quotes', 'text', False)
        db.create_custom_column('hc_status', '個人進度', 'text', False)
        rows = 'SELECT * FROM custom_columns ORDER BY id'
        before = list(db.backend.execute(rows))
        for ensure, _, _ in self.columns:
            self.assertFalse(ensure(gui))
        self.assertEqual(list(db.backend.execute(rows)), before)

    def test_legacy_titles_are_preserved_per_library(self):
        with tempfile.TemporaryDirectory(dir=config_dir) as folder:
            with closing(LibraryDatabase(folder)) as db:
                gui = SimpleNamespace(current_db=db, library_view=Mock())
                cache = db.new_api
                rating = cache.create_custom_column('hc_rating', 'Rating', 'rating', False)
                cache.create_custom_column('hc_notes', '筆記', 'comments', False)
                cache.set_pref('hardcover_sync_translated_columns', {'#hc_rating': rating})
            with closing(LibraryDatabase(folder)) as db:
                gui.current_db = db
                self.assertFalse(ui.ensure_hc_rating_column(gui))
                self.assertFalse(ui.ensure_hc_notes_column(gui))
                self.assertEqual(db.new_api.field_metadata['#hc_rating']['name'], 'Rating')
                self.assertEqual(db.new_api.field_metadata['#hc_notes']['name'], '筆記')
                self.assertEqual(db.new_api.pref('hardcover_sync_translated_columns'), {'#hc_rating': rating})
        other = self.column_library()
        other.current_db.new_api.create_custom_column('hc_rating', 'Rating', 'rating', False)
        self.assertFalse(ui.ensure_hc_rating_column(other))

    def test_existing_hidden_rating_and_display_are_preserved(self):
        gui = self.column_library()
        db = gui.current_db.new_api
        db.create_custom_column('hc_rating', 'Rating', 'rating', False,
                                display={'allow_half_stars': False, 'description': '保留'})
        db.set_pref(book_details.BOOK_DETAILS_PREF, [('authors', True)])
        before = list(db.backend.execute('SELECT * FROM custom_columns'))
        self.assertFalse(ui.ensure_hc_rating_column(gui))
        self.assertEqual(list(db.backend.execute('SELECT * FROM custom_columns')), before)
        self.assertEqual([list(v) for v in db.pref(book_details.BOOK_DETAILS_PREF)], [['authors', True]])

    def test_update_ignores_cached_version_module(self):
        from calibre.customize.ui import load_plugin

        self.assertEqual(_version.__version_tuple__, EXPECTED)
        self.assertEqual(_version.__version__, '.'.join(map(str, EXPECTED)))
        with patch.object(_version, '__version_tuple__', (0, 4, 0, 2)):
            self.assertEqual(load_plugin(str(ARCHIVE)).version, EXPECTED)

    def test_load_config_and_legacy_settings(self):
        self.assertEqual(self.plugin.version, EXPECTED)
        cfg.PLUGIN_PREFS['api_key'] = 'qa-token'
        cfg.PLUGIN_PREFS['requests_per_minute'] = 17
        cfg.PLUGIN_PREFS['auto_push'] = False
        cfg.PLUGIN_PREFS['unknown_future_option'] = 'preserve'
        widget = self.plugin.config_widget()
        self.assertEqual(widget.api_key.text(), 'qa-token')
        self.assertEqual(widget.requests_per_minute.value(), 17)
        self.assertFalse(widget.auto_push.isChecked())
        widget.save_settings()
        self.assertEqual(cfg.PLUGIN_PREFS['unknown_future_option'], 'preserve')
        self.assertEqual(cfg.get_api_key(), 'qa-token')
        widget.close()

    def test_action_genesis_on_local_qt(self):
        gui = QMainWindow()
        gui.keyboard = Mock()
        action = self.plugin.load_actual_plugin(gui)
        action.interface_action_base_plugin = self.plugin
        action.qaction = QAction(gui)
        action.genesis()
        self.assertIsNotNone(action.qaction.menu())
        self.assertIs(action.qaction.menu(), action.menu)
        gui.close()

    def response(self, payload):
        response = Mock()
        response.read.return_value = json.dumps(payload).encode('utf-8')
        context = Mock()
        context.__enter__ = Mock(return_value=response)
        context.__exit__ = Mock(return_value=False)
        return context

    def test_graphql_success_and_auth_errors(self):
        api = client.GraphQLClient('https://api.hardcover.app/v1/graphql')
        api.set_token('qa-token')
        for payload, expected in [({'data': {'editions': []}}, {'editions': []}), ({'data': None}, None)]:
            with patch.object(client.request, 'urlopen', return_value=self.response(payload)), patch.object(client, '_wait_for_rate_slot'), patch.object(client, '_record_request_completed'):
                self.assertEqual(api.execute('query QA { editions { id } }'), expected)
        for payload in ({'error': 'Unable to verify token'}, {'errors': [{'message': 'permission denied'}]}):
            with patch.object(client.request, 'urlopen', return_value=self.response(payload)), patch.object(client, '_wait_for_rate_slot'), patch.object(client, '_record_request_completed'):
                with self.assertRaises(client.GraphQLError):
                    api.execute('query QA { editions { id } }')

    def test_lookup_keeps_identifiers_and_reports_error_with_fallback(self):
        data = {'editions': [{'id': 22, 'title': 'QA', 'isbn_13': '9780306406157', 'book': {'id': 11, 'slug': 'qa-book'}}]}
        with patch.object(lookup.GraphQLClient, 'execute', return_value=data):
            result = lookup._lookup_hardcover('9780306406157', 'qa-token')[0]
        self.assertEqual((result.edition_id, result.book_id, result.book_slug), (22, 11, 'qa-book'))
        with patch.object(lookup, 'get_api_key', return_value='qa-token'), patch.object(lookup, '_lookup_hardcover', side_effect=client.GraphQLError('Unable to verify token')), patch.object(lookup, '_lookup_open_library', return_value=result):
            results, error = lookup.lookup_isbn_with_status('9780306406157')
        self.assertEqual(results, [result])
        self.assertTrue(error)
        with patch.object(lookup.GraphQLClient, 'execute', return_value=None):
            self.assertEqual(lookup._lookup_hardcover('9780306406157', 'qa-token'), [])

    def test_real_selection_dialog_warning_and_cancel(self):
        result = lookup.IsbnLookupResult(title='QA', authors='Test', format_type='E-Book', source='Hardcover', edition_id=22, book_id=11, book_slug='qa-book')
        with patch.object(select, 'Thread'):
            dialog = select.IsbnSelectDialog(None, [FoundIsbn('9780306406157', True)], 'QA')
        dialog._apply_row(0, result)
        dialog.table.setCurrentCell(0, 0)
        self.assertIs(dialog.selected_result(), result)
        self.assertEqual(dialog.selected_isbn(), '9780306406157')
        dialog._show_warning('QA token error')
        self.assertEqual(dialog._warning.text(), 'QA token error')
        dialog.reject()
        dialog._apply_row(0, None)
        self.assertIs(dialog.selected_result(), result)
        dialog.deleteLater()

    def test_save_selected_edition_preserves_other_identifiers(self):
        with tempfile.TemporaryDirectory(dir=config_dir) as folder:
            db = LibraryDatabase(folder)
            try:
                book_id = db.create_book_entry(Metadata('QA', ['Test']))
                db.new_api.set_field('identifiers', {book_id: {'custom': 'keep'}})
                gui = QMainWindow()
                gui.current_db = db
                gui.status_bar = Mock()
                owner = SimpleNamespace(gui=gui, _isbn_scan_counter=1)
                result = lookup.IsbnLookupResult(title='QA', authors='Test', format_type='E-Book', source='Hardcover', edition_id=22, book_id=11, book_slug='qa-book')
                dialog = Mock()
                dialog.DialogCode.Accepted = 1
                dialog.exec.return_value = 1
                dialog.selected_isbn.return_value = '9780306406157'
                dialog.selected_result.return_value = result
                with patch.object(ui, 'IsbnSelectDialog', return_value=dialog), patch.object(ui, 'info_dialog'):
                    ui.HardcoverSyncAction._on_isbns_found(owner, 1, book_id, ([FoundIsbn('9780306406157', True)], None))
                ids = db.new_api.field_for('identifiers', book_id)
                self.assertEqual(ids['custom'], 'keep')
                self.assertEqual(ids['hardcover-id'], '11')
                self.assertEqual(ids['hardcover-edition'], '22')
                self.assertEqual(ids['hardcover'], 'qa-book')
                self.assertEqual(ids['isbn'], '9780306406157')
                gui.close()
            finally:
                db.close()


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CompatibilityTests))
    raise SystemExit(not result.wasSuccessful())
