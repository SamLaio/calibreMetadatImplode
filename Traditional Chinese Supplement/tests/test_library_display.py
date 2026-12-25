import sys
import time
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_display_921 import painted, ui
from calibre.constants import numeric_version
from calibre.gui2 import Application, error_dialog, warning_dialog
from calibre.gui2.dialogs import message_box
from calibre.utils.config import config_dir
from qt.core import QApplication, QWidget


def copied(widget, module=message_box):
    with patch.object(module, 'QApplication') as fake:
        widget.copy_to_clipboard()
        return fake.clipboard.return_value.setText.call_args.args[0]


@unittest.skipUnless(numeric_version == (9, 21, 0), '僅適用於 calibre 9.21.0')
class LibraryDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or Application([])

    def setUp(self):
        self.parent = QWidget()
        self.addCleanup(self.parent.close)
        self.tr = ui.TranslationFilter()
        self.tr.start()
        self.addCleanup(self.tr.stop)
        self.assertTrue(self.tr.active)

    def tearDown(self):
        self.assertFalse(self.tr.failures)

    def show_box(self, box, hint=None):
        def state():
            return box.windowTitle(), box.msg.text(), box.det_msg.toPlainText(), copied(box)

        self.addCleanup(box.close)
        original = state()
        box.show()
        self.app.processEvents()
        self.tr.translate_safely(box)
        if hint:
            self.assertTrue(box._library_explanation.isVisible())
            self.assertIn(hint, box._library_explanation.text())
        else:
            self.assertFalse(hasattr(box, '_library_explanation'))
        self.assertEqual(state(), original)

    def test_restore_notes_only_in_restore_report(self):
        from calibre.db.restore import Restore
        from calibre.gui2.dialogs import restore_library
        r = Restore(config_dir)
        r.olddb = 'Malformed formats.db'
        r.notes_errors = [
            'Failed to read from document for authors:1 with error: demo',
            'Failed to parse document for: tags:1 with error: demo',
            'The item Malformed formats does not exist in the #demo column in the restored database, '
            'its notes will be restored if the item is created again',
            'Some resources for authors:1 were missing',
            'Failed to set note for tags:1 with error: demo',
            'Failed to preserve the notes for authors:1 with error: demo',
        ]
        report = r.report
        with patch.object(restore_library, 'warning_dialog') as warn:
            restore_library._show_success_msg(r, self.parent)
        args = warn.call_args.args
        box = warning_dialog(*args, det_msg=warn.call_args.kwargs['det_msg'])
        self.show_box(box)
        self.assertEqual(box.det_msg.toPlainText(), report)
        self.assertEqual(r.report, report)
        hints = box.det_msg.toolTip().splitlines()
        self.assertEqual(len(hints), 6)
        for text, key in zip(hints, ('讀取', '解析', '重新建立', '部分筆記資源', '設定', '保留')):
            self.assertIn(key, text)
        similar = report.partition('\t')[0] + '\tThe item name\tFailed to set note for Test'
        for msg, details in [('Test', report), (args[2], '\t' + r.notes_errors[0]), (args[2], similar)]:
            other = warning_dialog(*args[:2], msg, det_msg=details)
            self.show_box(other)
            self.assertFalse(other.det_msg.toolTip())

    def test_device_feedback_keeps_diagnostics(self):
        from calibre.devices.errors import UserFeedback
        from calibre.devices.kobo.driver import device_db_rows
        from calibre.gui2 import device

        def bad_rows():
            yield b'\x80'.decode()

        with self.assertRaises(UserFeedback) as caught:
            list(device_db_rows(bad_rows()))
        error = caught.exception
        with patch.object(device, 'error_dialog') as call:
            device.DeviceMixin.device_job_exception(self.parent, SimpleNamespace(exception=error))
        box = error_dialog(*call.call_args.args, det_msg=call.call_args.kwargs['det_msg'])
        self.show_box(box, 'Kobo 資料庫已損毀')
        self.assertEqual((box.msg.text(), box.det_msg.toPlainText()), (error.msg, error.details))
        self.show_box(error_dialog(*call.call_args.args, det_msg='Test'))

    def test_ssl_configuration_messages(self):
        from calibre.gui2 import ui as main
        from calibre.srv import loop
        for cert, key, hint in [('test.crt', '', 'ssl_keyfile'), ('', 'test.key', 'ssl_certfile'),
                                ('test.crt', 'test.key', 'PEM')]:
            with patch.object(loop.ssl, 'create_default_context') as context:
                context.return_value.load_cert_chain.side_effect = OSError('example')
                with self.assertRaises((loop.IncompleteSSLConfig, loop.InvalidSSLConfig)) as caught:
                    loop.check_ssl_config(cert, key)
                    loop.create_ssl_context(cert, key)
            with patch.object(main, 'error_dialog') as call:
                main.Main.content_server_start_failed(self.parent, str(caught.exception))
            box = error_dialog(*call.call_args.args)
            self.show_box(box, hint)
            self.assertIn(str(caught.exception), box.msg.text())
            self.show_box(error_dialog(self.parent, 'Test', box.msg.text()))

    def test_catalog_errors_keep_report_and_sort_values(self):
        from calibre.gui2.actions import catalog
        from calibre.library.catalogs.epub_mobi_builder import (
            AuthorSortMismatchException, CatalogBuilder, EmptyCatalogException,
        )
        builder = Mock(genres=[], books_to_catalog=[])
        builder.opts = SimpleNamespace(section_list=['Genres'], cli_environment=False, generate_descriptions=False,
                                       generate_authors=False, generate_titles=False, generate_series=False,
                                       generate_genres=True, fmt='mobi', log=Mock())
        builder._kf_books_by_author_sorter_author = lambda book: book['author_sort']
        books = [dict(author='Test by Test', author_sort=name) for name in ('Malformed formats', 'Test')]
        for action, args, hint in [(CatalogBuilder.build_sources, (), '正規表示式'),
                                   (CatalogBuilder.detect_author_sort_mismatches, (books,), '作者排序值'),
                                   (CatalogBuilder.fetch_books_by_title, (), '排除的書籍')]:
            builder.error = []
            with self.assertRaises((EmptyCatalogException, AuthorSortMismatchException)):
                action(builder, *args)
            job = SimpleNamespace(result=list(builder.error))
            with patch.object(catalog, 'error_dialog') as call:
                catalog.GenerateCatalogAction.catalog_generated(SimpleNamespace(gui=self.parent), job)
            report = list(job.result)
            box = error_dialog(*call.call_args.args)
            self.show_box(box, hint)
            self.assertEqual(report, job.result)
            self.assertIn(builder.error[1], box.msg.text())
            self.show_box(error_dialog(*call.call_args.args[:2], builder.error[1]))

    def test_check_library_categories_leave_rows_and_copy_intact(self):
        from calibre.db.legacy import LibraryDatabase
        from calibre.gui2.dialogs import check_library

        def defects(check, *args, **kwargs):
            check.malformed_paths.append(('Malformed formats', 'Malformed book paths', 1))
            check.malformed_formats.append(('Malformed book paths', 'Malformed formats', 2))

        with TemporaryDirectory(dir=config_dir) as tmp, closing(LibraryDatabase(tmp)) as db:
            box = check_library.CheckLibraryDialog(self.parent, db)
            with patch.object(check_library.CheckLibrary, 'scan_library', defects):
                box.run_the_check()
            report = box.text_results
            original = box.log.itemDelegate()
            box.show()
            self.app.processEvents()
            for key, value in [('malformed_paths', '書籍路徑格式有誤'), ('malformed_formats', '格式資料有誤')]:
                item = box.top_level_items[key]
                self.assertEqual(painted(box.log, box.log.indexFromItem(item, 0)), value)
                child = box.log.indexFromItem(item.child(0), 2)
                self.assertEqual(painted(box.log, child), child.data())
                self.assertIn(child.data(), report)
            self.assertEqual((box.text_results, copied(box, check_library)), (report, report))
            self.tr.stop()
            self.assertIs(box.log.itemDelegate(), original)
            box.close()

    def test_job_status_keeps_names_and_raw_progress(self):
        from calibre.gui2 import jobs
        from calibre.gui2.device import DeviceJob
        with patch.object(jobs, 'Server'), patch.object(jobs, 'ThreadedJobServer'):
            manager = jobs.JobManager()
        manager.timer.stop()
        ncx = 'NCX for descriptions'
        title = 'Book by Night by Author by Day'
        status = 'Processing book: ' + title
        for name, msg in [(None, status), ('gui_catalog', ncx), ('other', ncx), ('gui_catalog', status)]:
            if name:
                job = jobs.ParallelJob(name, msg, lambda x: None)
                job.start_time = time.time()
                job.notifications.put((.25, msg))
            else:
                job = DeviceJob(lambda: None, None, manager, description=msg)
                job.start_work()
                job.report_progress(.25, msg)
            job.update()
            manager.jobs.append(job)
        dialog = jobs.JobsDialog(None, manager)
        self.addCleanup(dialog.close)
        view = dialog.jobs_view
        before = [(j.description, j.status_text, j.percent, j.run_state) for j in manager.jobs]
        dialog.show()
        self.app.processEvents()
        for row in range(4):
            index = view.model().index(row, 1)
            source = view.model().mapToSource(index).row()
            self.assertEqual(index.data(), before[source][1])
            self.assertEqual(painted(view, index), ('正在處理書籍：' + title, '書籍簡介的 NCX', ncx, status)[source])
            name = view.model().index(row, 0)
            self.assertEqual(painted(view, name), name.data())
        self.assertEqual([(j.description, j.status_text, j.percent, j.run_state) for j in manager.jobs], before)


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LibraryDisplayTests))
    raise SystemExit(not result.wasSuccessful())
