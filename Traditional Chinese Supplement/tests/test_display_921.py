import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import ui
from calibre.constants import numeric_version
from calibre.gui2 import Application
from calibre_plugins.traditional_chinese_supplement import choice_display as choices
from calibre_plugins.traditional_chinese_supplement.polish_text import REPORT_HINTS, COUNT_HINTS
from qt.core import (QApplication, QDialog, QEvent, QHelpEvent, QPoint, QStyleOptionViewItem,
                     QTextCursor, QToolTip)


def painted(widget, index):
    option = QStyleOptionViewItem()
    widget.itemDelegate().initStyleOption(option, index)
    return option.text


@unittest.skipUnless(numeric_version == (9, 21, 0), '僅適用於 calibre 9.21.0')
class Display921Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or Application([])

    def enable(self, *windows):
        self.tr = ui.TranslationFilter()
        self.tr.start()
        self.addCleanup(self.tr.stop)
        for window in windows:
            self.addCleanup(window.close)
            window.show()
        self.app.processEvents()
        self.assertFalse(self.tr.failures)

    def test_world_and_rules_keep_native_values(self):
        from calibre.gui2.cyoa.world import WorldEditWidget
        from calibre.gui2.html_transform_rules import RuleEdit, TagAction

        world, rule = WorldEditWidget(None), RuleEdit()
        world.title_edit.setText('Anime')
        action = rule.findChild(TagAction)
        action.action_data.setText('<span class="Anime">has class</span>')
        combos = [(world.art_style_combo, choices.ART), (world.pace_combo, choices.PACE),
                  (world.tone_combo, choices.TONE), (world.narration_combo, choices.NARRATION),
                  (rule.match_type, choices.MATCH)]

        def state():
            return (world.current_world, rule.rule,
                    [(cb.currentIndex(), [(cb.itemText(i), cb.itemData(i)) for i in range(cb.count())])
                     for cb, _ in combos])

        before = state()
        originals = [(cb.itemDelegate(), cb.labelDrawingMode()) for cb, _ in combos]
        self.enable(world, rule)
        seen = set()
        for cb, translation in combos:
            for i in range(cb.count()):
                text = painted(cb, cb.model().index(i, 0))
                if cb.itemData(i) in translation:
                    source, target = translation[cb.itemData(i)]
                    self.assertEqual((cb.itemText(i), text), (source, target))
                    seen.add(source)
                else:
                    self.assertEqual(text, cb.itemText(i))
        self.assertEqual(len(seen), 21)
        self.assertEqual(state(), before)
        for code, target in zip(('insert', 'insert_end', 'prepend', 'append'), choices.ACTION_HELP.values()):
            action.action_type.setCurrentIndex(action.action_type.findData(code))
            self.app.processEvents()
            self.assertEqual(action.action_desc.text(), target)
            self.assertEqual(action.as_dict, {'type': code, 'data': '<span class="Anime">has class</span>'})
        self.assertEqual(world.title_edit.text(), 'Anime')
        self.tr.stop()
        self.assertEqual([(cb.itemDelegate(), cb.labelDrawingMode()) for cb, _ in combos], originals)

    def test_combo_scope_and_restoration(self):
        from qt.core import QComboBox, QStyledItemDelegate
        cb = QComboBox()
        self.addCleanup(cb.close)
        cb.addItem('Anime', 'custom')
        cb.addItem('Custom', 'anime')
        original = cb.itemDelegate()
        self.enable(cb)
        self.assertIs(cb.itemDelegate(), original)
        cb.setEditable(True)
        original = cb.itemDelegate()
        self.tr.draw_combo(cb, choices.ART)
        self.assertIs(cb.itemDelegate(), original)
        cb.setEditable(False)
        self.tr.draw_combo(cb, choices.ART)
        self.assertEqual([painted(cb, cb.model().index(i, 0)) for i in range(2)], ['Anime', 'Custom'])
        class CustomDelegate(QStyledItemDelegate):
            pass
        custom = CustomDelegate(cb)
        cb.setItemDelegate(custom)
        self.tr.draw_combo(cb, choices.ART)
        self.tr.stop()
        self.assertIs(cb.itemDelegate(), custom)

    def test_tweak_names_are_painted_only(self):
        from calibre.gui2.preferences.tweaks import ConfigWidget
        from calibre_plugins.traditional_chinese_supplement.preferences import TWEAKS
        panel = ConfigWidget()
        panel.genesis(SimpleNamespace())
        panel.initialize()
        view = panel.tweaks_view
        model = view.model()
        before = [(t.name, t.edit_text) for t in model.tweaks]
        self.enable(panel)
        seen = set()
        for n, tweak in enumerate(model.tweaks):
            index = model.index(n, 0)
            key = tweak.var_names[0]
            if key in TWEAKS:
                self.assertEqual(painted(view, index), TWEAKS[key][0])
                seen.add(key)
            self.assertEqual(index.data(), before[n][0])
        self.assertEqual(len(seen), 8)
        self.assertEqual([(t.name, t.edit_text) for t in model.tweaks], before)

    def test_transfer_size_only_in_device_status(self):
        from calibre.devices.mtp.driver import UploadProgress
        from calibre.gui2 import jobs
        from calibre.gui2.device import DeviceJob
        with patch.object(jobs, 'Server'), patch.object(jobs, 'ThreadedJobServer'):
            manager = jobs.JobManager()
        manager.timer.stop()
        job = DeviceJob(lambda: None, None, manager, description='Test')
        job.start_work()
        manager.jobs.append(job)
        progress = UploadProgress(job.report_progress, 0, 1, 'A (1 of 4).epub', 0)
        progress(1024, 4096)
        job.update()
        dialog = jobs.JobsDialog(None, manager)
        view = dialog.jobs_view
        original = view.itemDelegate()
        self.enable(dialog)
        index = view.model().index(0, 1)
        for current, total, amounts in [(1024, 4096, '1 KB，共 4 KB'), (12, 524288, '12 B，共 512 KB'),
                                        (16840, 3434232043, '16.4 KB，共 3.1 GB')]:
            progress(current, total)
            job.update()
            before = job.status_text, job.percent, job.description, job.run_state
            self.assertEqual(painted(view, index), f'正在傳送 A (1 of 4).epub 至裝置（已傳送 {amounts}）')
            self.assertEqual(index.data(), before[0])
            self.assertEqual((job.status_text, job.percent, job.description, job.run_state), before)
        for text in ('Transferring Test to device (1 of 4)', 'Transferring Test to device (1 file of 4 files)'):
            self.assertEqual(choices.job_status(index, text), text)
        with patch.object(manager, 'row_to_job', return_value=Mock(status_text=job.status_text)):
            self.assertEqual(choices.job_status(index, job.status_text), job.status_text)
        self.tr.stop()
        self.assertIs(view.itemDelegate(), original)

    def test_search_errors_keep_original_query_message_and_history(self):
        from calibre.db.search import DateSearch, NumericSearch, REGEXP_MATCH, _match
        from calibre.gui2.search_box import SearchBox2
        from calibre.utils.search_query_parser import ParseException
        box = SearchBox2()
        box.initialize('main_search_history')
        self.enable(box)
        for query, fail, hint in (
                ('title:~(', lambda: _match('(', ['a'], REGEXP_MATCH), '無效的正規表示式'),
                ('date:999999yearsago', lambda: DateSearch()('999999yearsago', lambda: []), '日期超出範圍'),
                ('size:22', lambda: NumericSearch()('22', lambda: [('abc', {1})], 'size', 'int', {1}), '欄位 size')):
            with self.assertRaises(ParseException) as caught:
                fail()
            msg = caught.exception.msg
            box.setEditText(query)
            box.search_done(msg)
            history = [box.itemText(i) for i in range(box.count())]
            with patch.object(QToolTip, 'showText') as show:
                self.app.sendEvent(box, QHelpEvent(QEvent.Type.ToolTip, QPoint(), box.mapToGlobal(QPoint())))
                self.assertIn(hint, show.call_args.args[1])
            self.assertEqual((box.currentText(), box.toolTip()), (query, msg))
            self.assertEqual(history, [box.itemText(i) for i in range(box.count())])
        box.search_done('Date out of range: <b>')
        self.assertIn('&lt;b&gt;', choices.search_hint(box))
        box.search_done('lastmonth')
        self.assertIsNone(choices.search_hint(box))

    def test_password_error_keeps_validation_and_copy(self):
        from calibre.gui2 import error_dialog
        from calibre.gui2.preferences import server
        from calibre.srv.users import validate_password
        user = server.NewUser({})
        self.enable(user)
        value = 'test\x07value'
        user.uw.setText('example')
        user.p1.setText(value)
        user.p2.setText(value)
        with patch.object(server, 'error_dialog') as error:
            user.accept()
        dialog = error_dialog(*error.call_args.args, show=False)
        self.addCleanup(dialog.close)
        dialog.show()
        self.app.processEvents()
        self.assertIn('密碼不得包含控制字元', dialog._password_explanation.text())
        self.assertEqual(dialog.msg.text(), validate_password(value))
        self.assertFalse(user.result() or user.user_data)
        self.assertEqual((user.p1.text(), user.p2.text()), (value, value))

    def test_language_news_and_encoding_keep_settings(self):
        from calibre.ebooks.conversion.plumber import create_dummy_plumber
        from calibre.gui2.convert.look_and_feel import LookAndFeelWidget
        from calibre.gui2.dialogs.scheduler import SchedulerDialog
        from calibre.gui2.preferences.look_feel_tabs.main_interface import MainInterfaceTab
        from calibre.web.feeds.recipes.model import RecipeModel
        plumber = create_dummy_plumber('txt', 'epub')
        look = LookAndFeelWidget(None, plumber.get_option_by_name, plumber.get_option_help)
        tab = MainInterfaceTab(None)
        tab.genesis(Mock())
        tab.initialize()
        cb = tab.opt_language
        model = RecipeModel()
        dialog = SchedulerDialog(model)

        def state():
            return (look.commit_options(), cb.currentIndex(), [(cb.itemData(i), cb.itemText(i)) for i in range(cb.count())],
                    [(cat.category, cat.sortq, [(c.urn, c.title) for c in cat.children]) for cat in model.root.children])

        before = state()
        self.enable(look, tab, dialog)
        for widget in (look.opt_input_encoding, look.label_3):
            self.assertEqual(widget.toolTip(), choices.ENCODING_HELP)
            self.assertEqual(widget.whatsThis(), choices.ENCODING_HELP)
        self.assertEqual(look.opt_input_encoding._help, choices.ENCODING)
        self.assertEqual(painted(cb, cb.model().index(cb.findData('sr@latin'), 0)), '塞爾維亞文（拉丁字母）')
        changed = []
        for i in range(model.rowCount()):
            index = model.index(i, 0)
            shown = painted(dialog.recipes, index)
            if shown != index.data():
                self.assertIn('（', shown)
                changed.append(index)
        self.assertTrue(changed)
        self.assertEqual(before, state())

    def test_polish_hints_leave_title_and_log_untouched(self):
        samples = REPORT_HINTS.copy()
        for source, target in COUNT_HINTS.items():
            for n in (0, 2, 19):
                samples[source.format(n)] = target.format(n)
        self.assertEqual((len(REPORT_HINTS), len(samples)), (12, 27))
        self.check_report('No errors found', samples, ['Found 3 errors in Test'])

    def test_image_hints_and_info_are_only_in_report(self):
        samples = {
            'Skipping conversion of A.png as A.jpg already exists': 'A.jpg 已存在，略過 A.png 的轉換',
            '山.png converted to 山.jpg [4 KB → 1 KB, 75.0% reduction]':
                '已將 山.png 轉換為 山.jpg [4 KB → 1 KB，減少 75.0%]',
            'Skipping animated GIF sample.gif: converting it to WEBP would lose the animation':
                '略過 GIF 動畫 sample.gif，因為轉換為 WEBP 會失去動畫效果',
            '圖 1.png compressed from 1.2 MB to 843 KB [31.4% reduction]':
                '已將 圖 1.png 從 1.2 MB 壓縮至 843 KB [減少 31.4%]',
            'Total image filesize increased from 400 B to 1 KB [156.0% increase, 2 images changed]':
                '圖片檔案總大小從 400 B 增至 1 KB [增加 156.0%，已變更 2 張圖片]',
            'Failed to parse the SVG image A.svg, not removing any images, as it might reference them':
                '無法剖析 SVG 圖片 A.svg。該圖片可能參照其他圖片，因此不移除任何圖片',
            'Removing unused image: images/A&B.png': '<p>正在移除未使用的圖片：images/A&amp;B.png</p>',
        }
        for n, noun in ((1, 'file'), (3, 'files')):
            prefix = f'PNG conversion: {n} {noun} converted, '
            samples[prefix + 'no size change'] = f'PNG 轉換：已轉換 {n} 個檔案，大小不變'
            samples[prefix + 'total size changed from 1 KB to 2 KB [-100.0% reduction]'] = (
                f'PNG 轉換：已轉換 {n} 個檔案，總大小從 1 KB 變為 2 KB [增加 100.0%]')
        samples['[Info] text/ch1.xhtml:2: Test'] = '資訊'
        unknown = ['Info', 'Ignore [Info] Test', 'Removing unused image:', 'a compressed from 1 to 2 [5.0% reduction]',
                   'Skipping conversion of A as B.png as C.jpg already exists',
                   'A converted to B.png converted to C.jpg [4 KB → 1 KB, 75.0% reduction]']
        self.check_report('Removing unused image: cover.jpg', samples, unknown)

    def check_report(self, title, samples, unknown):
        parent = QDialog()
        self.addCleanup(parent.close)
        report = ui.Report(parent)
        log = '\n\n'.join([*samples, *unknown])
        job = Mock(details=log)
        report.show_report(title, 1, [], job, log)
        original = report.view.toPlainText()
        self.enable(report)
        view = report.view
        viewport = view.viewport()
        with patch.object(QToolTip, 'showText') as show:
            block = view.document().begin()
            for line, hint in [(title, None), *samples.items(), *dict.fromkeys(unknown).items()]:
                self.assertEqual(block.text(), line)
                view.setTextCursor(QTextCursor(block))
                view.ensureCursorVisible()
                self.app.processEvents()
                pos = view.cursorRect().center()
                show.reset_mock()
                self.app.sendEvent(viewport, QHelpEvent(QEvent.Type.ToolTip, pos, viewport.mapToGlobal(pos)))
                if hint is None:
                    show.assert_not_called()
                else:
                    self.assertEqual(show.call_args.args[1], hint)
                block = block.next()
        self.assertEqual((view.toPlainText(), report.current_log, job.details), (original, log, log))


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Display921Tests))
    raise SystemExit(not result.wasSuccessful())
