"""Run with calibre-debug and CALIBRE_CONFIG_DIRECTORY inside dist/."""
import copy
import hashlib
import importlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from calibre.gui2 import Application
from calibre.customize.ui import add_plugin, config, disable_plugin, is_disabled, plugin_dir
from calibre.utils.config import config_dir
from qt.core import QEventLoop, QTimer, Qt

ROOT = Path(__file__).resolve().parents[2]
if not Path(config_dir).resolve().is_relative_to((ROOT / 'dist').resolve()):
    raise RuntimeError('測試僅能使用 dist 下的隔離設定。')
app = Application([])
plugin = add_plugin(str(ROOT / 'dist/Plugin Hub.zip'))
core = importlib.import_module('calibre_plugins.plugin_hub.core')
ui = importlib.import_module('calibre_plugins.plugin_hub.ui')
SOURCE = 'github:example/plugins'
NAME = 'Updater Native Fixture'


def package(path, version, source=SOURCE):
    with ZipFile(path, 'w') as z:
        z.writestr('__init__.py', f'''from calibre.customize import InterfaceActionBase
class Fixture(InterfaceActionBase):
 name={NAME!r}
 version={version!r}
 author='Test'
 supported_platforms=['windows','osx','linux']
 minimum_calibre_version=(9,19,0)
''')
    content_sha = core.payload_digest(path)
    with ZipFile(path, 'a') as z:
        z.writestr(core.IDENTITY, json.dumps({'id': 'example.fixture', 'source': source, 'sha256': content_sha}))
    return path.read_bytes()


class NativeTests(unittest.TestCase):
    def test_main_layout_roundtrip(self):
        prefs = ui.hub_preferences()
        previous = prefs.get('main_layout', {})
        self.addCleanup(lambda: ui.hub_preferences().__setitem__('main_layout', previous))
        prefs['main_layout'] = {'size': [None, 3], 'widths': [12]}
        with patch.object(ui.UpdaterDialog, 'screen') as screen:
            from qt.core import QRect
            screen.return_value.availableGeometry.return_value = QRect(0, 0, 1920, 1080)
            first = ui.UpdaterDialog(None)
            first.resize(1420, 790)
            first.table.setColumnWidth(1, 275)
            first.table.setColumnWidth(7, 222)
            first.show()
            app.processEvents()
            expected = [first.table.columnWidth(i) for i in range(8)]
            first.close()
            second = ui.UpdaterDialog(None)
            self.assertEqual((second.width(), second.height()), (1420, 790))
            self.assertEqual([second.table.columnWidth(i) for i in range(8)], expected)
            self.assertEqual(expected[7], 222)
            second.reject()
            screen.return_value.availableGeometry.return_value = QRect(0, 0, 1100, 720)
            small = ui.UpdaterDialog(None)
            self.assertLessEqual(small.width(), 1100)
            self.assertLessEqual(small.height(), 720)


    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'dist')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        old = self.root / 'old.zip'
        package(old, (0, 1))
        add_plugin(str(old))
        disable_plugin(NAME)
        self.old_sha = core.payload_digest(Path(plugin_dir) / (NAME + '.zip'))
        self.old_package_sha = core.digest(Path(plugin_dir) / (NAME + '.zip'))
        self.data = package(self.root / 'new.zip', (0, 2))
        self.entry = dict(id='example.fixture', source=SOURCE, name=NAME, version=[0, 2],
                          minimum_calibre_version=[9, 19, 0], supported_platforms=['windows', 'osx', 'linux'],
                          size=len(self.data), sha256=core.payload_digest(self.root / 'new.zip'),
                          package_sha256=hashlib.sha256(self.data).hexdigest(), asset='tool.zip',
                          observed_sha256=self.old_sha, repo='Example/Plugins',
                          url='https://github.com/Example/Plugins/releases/download/v1/tool.zip')
        self.bindings = {NAME: {'id': 'example.fixture', 'source': SOURCE}}

    def run_install(self, data=None):
        return core.install([self.entry], self.bindings, self.root / 'backups', lambda *args: self.data if data is None else data)

    def test_official_new_install_and_local_change(self):
        from calibre.customize.ui import remove_plugin
        data, entry = self.prefix_candidate()
        entry.update(mode='calibre-official', source='calibre:official', id='calibre:official:123',
                     minimum_calibre_version=[9, 19, 0], supported_platforms=['linux', 'osx', 'windows'],
                     package_sha256=None, size=None, fresh=True, observed_sha256='')
        remove_plugin(NAME)
        bindings = {}
        result = core.install([entry], bindings, self.root, lambda *args: data, force=True)
        self.assertEqual(result['installed'], [NAME], result)
        local = core.installed_plugins()
        self.assertEqual(bindings[NAME]['digest_origin'], 'local')
        self.assertEqual(bindings[NAME].pop('official_fingerprint'), core.official_fingerprint(entry))
        from calibre_plugins.plugin_hub import calibre_official
        with patch.object(calibre_official, 'directory', return_value=([entry], [])), \
                patch.object(calibre_official, 'download', side_effect=AssertionError('unexpected download')):
            report = core.check([], bindings, official=True)
        row = next(r for r in report['rows'] if r['name'] == NAME)
        self.assertEqual(row['status'], core.tr('Up to date'))
        self.assertEqual(row['observed_binding'], bindings[NAME])
        baseline = copy.deepcopy(bindings)
        for field, value in (('size', 123), ('last_modified', 'later'), ('url', 'other')):
            changed = dict(entry, **{field: value})
            core.backfill_official([changed], local, bindings)
            self.assertEqual(bindings, baseline)
            row = core.evaluate_catalog([changed], local, bindings, True, [])['rows']
            item = next(r for r in row if r['name'] == NAME)
            self.assertEqual(item['status'], core.tr('Official release information changed'))
            self.assertFalse(item['eligible'])
        for candidate in (dict(entry, version=[99]), dict(entry, id='other')):
            previous = {NAME: dict(bindings[NAME])}
            previous[NAME].pop('official_fingerprint')
            core.backfill_official([candidate], local, previous)
            self.assertNotIn('official_fingerprint', previous[NAME])
        self.assertEqual(bindings[NAME]['package_sha256'], hashlib.sha256(data).hexdigest())
        self.assertEqual(core.inventory({NAME: local[NAME]}, bindings, [entry], True)[0]['symbol'], '✓')
        with ZipFile(local[NAME]['path'], 'a') as z:
            z.writestr('extra.txt', 'local change')
        local = core.installed_plugins()
        row = core.inventory({NAME: local[NAME]}, bindings, [], False)[0]
        self.assertEqual(row['symbol'], '!')
        bindings[NAME].pop('official_fingerprint')
        core.backfill_official([entry], local, bindings)
        self.assertNotIn('official_fingerprint', bindings[NAME])
        self.assertFalse(row['eligible'])
        bindings[NAME]['local_baseline'] = local[NAME]['package_sha256']
        self.assertEqual(core.inventory({NAME: local[NAME]}, bindings, [entry], True)[0]['symbol'], '△')

    def test_official_version_never_changes_tracking(self):
        local = core.installed_plugins()[NAME]
        self.bindings[NAME].update(installed_from=dict(self.bindings[NAME]), package_sha256=local['package_sha256'])
        for number in ([0, 0], [0, 1], [99, 2]):
            other = dict(self.entry, source='calibre:official', version=number, eligible=True)
            tracked = dict(self.entry, eligible=False)
            row = core.inventory({NAME: local}, self.bindings, [other, tracked], True)[0]
            self.assertEqual(row['symbol'], '○')
            self.assertEqual(row['official_version'], number)
            self.assertEqual(row['source'], SOURCE)
            self.assertFalse(row['eligible'])

    def test_official_index_rejects_paths_and_truncated_data(self):
        import bz2
        from calibre_plugins.plugin_hub import calibre_official
        item = dict(self.entry, index_name=NAME, file='123.zip', deprecated=False)
        data = bz2.compress(json.dumps({'ok': item, 'bad': dict(item, file='../123.zip')}).encode())
        entries, issues = calibre_official.parse(data, set())
        self.assertEqual(len(entries), 1)
        self.assertEqual(len(issues), 1)
        with self.assertRaises(ValueError):
            calibre_official.parse(data[:-3], set())

    def test_switch_requires_explicit_replace_and_respects_backup(self):
        entry = dict(self.entry, source='calibre:official', mode='calibre-official', package_sha256=None)
        for replace, backup in [(False, True), (True, False)]:
            result = core.install([dict(entry, replace=replace)], self.bindings, self.root,
                                  lambda *args: self.data, force=True, auto_backup=backup)
            self.assertEqual(bool(result['installed']), replace, result)
            self.assertFalse(result['backups'])

    def test_browse_links_and_manual_width_after_filter(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        for official, repo, target in (
                (True, 'calibre', 'https://www.mobileread.com/forums/showthread.php?t=123'),
                (False, 'Example/Plugins', 'https://github.com/Example/Plugins'),
                (False, 'https://git.example.test/user/repo', 'https://git.example.test/user/repo')):
            dialog.catalog = [dict(self.entry, name=name, installed=False, status='test',
                                   source='calibre:official' if official else core.source_id(repo),
                                   repo=repo if name == 'Target' else 'Other/Repo', author='a' * 1000,
                                   thread_url=target if name == 'Target' else 'https://example.org')
                              for name in ('Other', 'Target')]

            def inspect_dialog(window):
                table = window.findChild(ui.QTableWidget)
                self.assertLess(table.columnWidth(3), 300)
                table.setColumnWidth(3, 151)
                table.horizontalHeader().moveSection(2, 1)
                window.findChild(ui.QLineEdit).setText('Target')
                self.assertEqual(table.columnWidth(3), 151)
                self.assertEqual(table.rowCount(), 1)
                with patch.object(ui, 'QApplication') as application:
                    table.cellDoubleClicked.emit(0, 0)
                    application.clipboard().setText.assert_called_once_with('Target')
                table.cellDoubleClicked.emit(0, 2)
                return ui.QDialog.DialogCode.Rejected

            with patch.object(ui.QDialog, 'exec', inspect_dialog), patch.object(ui, 'open_url') as opened:
                dialog.browse(official)
                opened.assert_called_once()
                self.assertEqual(opened.call_args.args[0].toString(), target)

    def test_official_search_for_new_plugins_only(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        dialog.catalog = [dict(self.entry, source='calibre:official', installed=installed,
                               status='test', name=name, author='Example') for name, installed in
                          [(NAME, True), ('New', False)]]

        def select(window):
            table = window.findChild(ui.QTableWidget)
            self.assertEqual(table.rowCount(), 1)
            table.selectRow(0)
            return ui.QDialog.DialogCode.Accepted

        with patch.object(ui.QDialog, 'exec', select), patch.object(dialog, 'confirm_install') as confirm:
            dialog.browse(True)
        self.assertTrue(confirm.call_args.args[0]['fresh'])
        self.assertEqual(confirm.call_args.args[0]['name'], 'New')

    def test_gitea_mirror_preserves_publisher_identity(self):
        repo = 'https://git.example.test/sam/plugins'
        self.entry.update(source=core.source_id(repo), repo=repo,
                          identity_source=SOURCE, url=repo+'/releases/download/v1/tool.zip')
        self.bindings[NAME] = dict(id=self.entry['id'], source=self.entry['source'],
                                   accepted_sha256=self.old_sha)
        result = self.run_install()
        self.assertEqual(result['installed'], [NAME])
        stamp = core.identity(Path(plugin_dir) / (NAME + '.zip'))
        self.assertEqual(stamp['source'], SOURCE)
        self.assertEqual(self.bindings[NAME]['source'], core.source_id(repo))
        current = core.installed_plugins()
        row = core.plan(self.entry, current, self.bindings, [9,19,0], 'windows')
        self.assertEqual(row['status'], '內容相同')

    def test_gitea_mirror_rejects_wrong_package_identity(self):
        repo = 'https://git.example.test/sam/plugins'
        self.entry.update(source=core.source_id(repo), repo=repo,
                          identity_source='github:other/plugins', url=repo+'/releases/download/v1/tool.zip')
        self.bindings[NAME] = dict(id=self.entry['id'], source=self.entry['source'],
                                   accepted_sha256=self.old_sha)
        result = self.run_install()
        self.assertEqual(result['installed'], [])
        self.assertTrue(result['failed'])
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)

    def test_gitea_token_is_separate_from_github_token(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        dialog.prefs['github_token'] = 'github_fixture'
        dialog.prefs['gitea_tokens'] = {}
        def accept(widget):
            field = widget.findChild(ui.QLineEdit)
            self.assertEqual(field.echoMode(), ui.QLineEdit.EchoMode.Password)
            field.setText('gitea_fixture')
            return ui.QDialog.DialogCode.Accepted
        with patch.object(ui.QDialog, 'exec', accept):
            dialog.edit_gitea_token('https://git.example.test/sam/plugins')
        self.assertEqual(dialog.prefs['github_token'], 'github_fixture')
        self.assertEqual(dialog.prefs['gitea_tokens'], {'https://git.example.test': 'gitea_fixture'})
        with patch.object(ui.QDialog, 'exec', return_value=ui.QDialog.DialogCode.Rejected):
            dialog.edit_gitea_token('https://git.example.test/sam/plugins')
        self.assertEqual(dialog.prefs['gitea_tokens'], {'https://git.example.test': 'gitea_fixture'})

    def test_no_backup_install_leaves_no_recovery_files(self):
        result = core.install([self.entry], self.bindings, self.root / 'backups', lambda *a: self.data, auto_backup=False)
        self.assertEqual(result['installed'], [NAME])
        self.assertEqual(result['backups'], [])
        self.assertFalse((self.root / 'backups').exists())
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.entry['package_sha256'])
        self.assertTrue(is_disabled(NAME))

    def private_settings(self):
        import shutil
        folder = Path(plugin_dir) / NAME
        folder.mkdir()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        config_file = Path(plugin_dir) / 'updater_native_fixture.json'
        config_file.write_bytes(b'{"option": true}')
        self.addCleanup(config_file.unlink, missing_ok=True)
        nested = folder / 'account' / 'test.bin'
        nested.parent.mkdir()
        nested.write_bytes(b'fixture')
        return config_file, nested

    def test_backup_private_settings(self):
        settings, nested = self.private_settings()
        result = self.run_install()
        self.assertFalse(result['failed'])
        saved = Path(result['backups'][0]) / 'settings/plugins'
        self.assertEqual((saved / settings.name).read_bytes(), settings.read_bytes())
        self.assertEqual((saved / NAME / 'account/test.bin').read_bytes(), b'fixture')
        self.assertFalse((saved / 'plugin_hub.json').exists())
        self.assertFalse((saved / 'github_plugin_updater.json').exists())

    def test_no_backup_failure_still_rolls_back(self):
        settings, nested = self.private_settings()
        before = dict(config['plugins'])
        def fail(path):
            settings.write_bytes(b'changed')
            nested.unlink()
            nested.with_name('unwanted').write_bytes(b'partial')
            Path(plugin_dir, NAME + '.zip').write_bytes(b'broken')
            config['plugins'] = {}
            raise RuntimeError('模擬無備份安裝失敗')
        with patch('calibre.customize.ui.add_plugin', side_effect=fail):
            result = core.install([self.entry], self.bindings, None, lambda *a: self.data, auto_backup=False)
        self.assertIn('模擬無備份安裝失敗', result['failed'][0])
        self.assertEqual(result['backups'], [])
        self.assertEqual(dict(config['plugins']), before)
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)
        self.assertTrue(is_disabled(NAME))
        self.assertEqual(settings.read_bytes(), b'{"option": true}')
        self.assertEqual(nested.read_bytes(), b'fixture')
        self.assertFalse(nested.with_name('unwanted').exists())

    def test_auto_backup_checkbox_persists_and_install_job_uses_it(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        self.addCleanup(lambda: dialog.prefs.__setitem__('auto_backup', True))
        dialog.auto_backup.setChecked(False)
        self.assertFalse(dialog.prefs['auto_backup'])
        reopened = ui.UpdaterDialog(None)
        self.addCleanup(reopened.close)
        self.assertFalse(reopened.auto_backup.isChecked())
        with patch.object(dialog, 'selected', return_value=[dict(self.entry, status='可更新', eligible=True)]), patch.object(ui.QMessageBox, 'question', return_value=ui.QMessageBox.StandardButton.Yes) as confirm, patch.object(dialog, 'start') as start:
            dialog.install_selected()
        self.assertIs(start.call_args.args[0]['auto_backup'], False)
        confirm.assert_not_called()
        reopened.auto_backup.setChecked(True)
        self.assertTrue(reopened.prefs['auto_backup'])

    def test_token_dialog_masks_saves_clears_and_preserves_sources(self):
        dialog = ui.UpdaterDialog(None)
        dialog.prefs['sources'] = ['https://github.com/Example/Plugins']
        def accept(widget):
            field = widget.findChild(ui.QLineEdit)
            self.assertEqual(field.echoMode(), ui.QLineEdit.EchoMode.Password)
            field.setText(' github_pat_fixture ')
            return ui.QDialog.DialogCode.Accepted
        with patch.object(ui.QDialog, 'exec', accept):
            dialog.edit_token()
        self.assertEqual(dialog.prefs['github_token'], 'github_pat_fixture')
        with patch.object(ui.QDialog, 'exec', return_value=ui.QDialog.DialogCode.Rejected):
            dialog.edit_token()
        self.assertEqual(dialog.prefs['github_token'], 'github_pat_fixture')
        def clear(widget):
            widget.findChild(ui.QLineEdit).clear()
            return ui.QDialog.DialogCode.Accepted
        with patch.object(ui.QDialog, 'exec', clear):
            dialog.edit_token()
        self.assertEqual(dialog.prefs['github_token'], '')
        self.assertEqual(dialog.prefs['sources'], ['https://github.com/Example/Plugins'])
        dialog.close()

    def test_sources_dialog_has_token_button_in_footer(self):
        dialog = ui.UpdaterDialog(None)
        def inspect(widget):
            buttons = [b for b in widget.findChildren(ui.QPushButton) if b.text() == '設定 GitHub 存取權杖']
            self.assertEqual(len(buttons), 1)
            footer = widget.layout().itemAt(widget.layout().count() - 1).layout()
            self.assertIs(footer.itemAt(0).widget(), buttons[0])
            return ui.QDialog.DialogCode.Rejected
        with patch.object(ui.QDialog, 'exec', inspect):
            dialog.edit_sources()
        dialog.close()

    def test_native_install_preserves_disabled_and_recovery_package(self):
        result = self.run_install()
        self.assertEqual(result['installed'], [NAME], result)
        self.assertTrue(is_disabled(NAME))
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.entry['package_sha256'])
        backup = Path(result['backups'][0])
        self.assertEqual(core.digest(backup / (NAME + '-0.1.zip')), self.old_package_sha)
        self.assertEqual(json.loads((backup / 'state.json').read_text(encoding='utf-8'))['name'], NAME)
        self.assertEqual(self.bindings[NAME]['accepted_sha256'], self.entry['sha256'])

    def test_hash_mismatch_does_not_load_or_install(self):
        with patch('calibre.customize.ui.load_plugin', side_effect=AssertionError('不可載入')):
            result = self.run_install(b'wrong')
        self.assertEqual(result['installed'], [])
        self.assertIn('SHA-256', result['failed'][0])
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)

    def test_identity_mismatch_rejected_before_loading(self):
        self.data = package(self.root / 'wrong.zip', (0, 2), 'github:other/repo')
        self.entry.update(size=len(self.data), sha256=core.payload_digest(self.root / 'wrong.zip'), package_sha256=hashlib.sha256(self.data).hexdigest())
        with patch('calibre.customize.ui.load_plugin', side_effect=AssertionError('不可載入')):
            result = self.run_install()
        self.assertIn('身分', result['failed'][0])

    def test_official_compatibility_intersection(self):
        from calibre.constants import iswindows, ismacos
        host = 'windows' if iswindows else 'osx' if ismacos else 'linux'
        data, candidate = self.prefix_candidate()
        entry = dict(candidate, mode='calibre-official', source='calibre:official', replace=True,
                     minimum_calibre_version=[0, 9, 42], supported_platforms=[host])
        def attempt(item, package=data):
            return core.install([item], self.bindings, self.root / 'backup', lambda *_: package, force=True)
        for incompatible in (dict(entry, minimum_calibre_version=[9999]),
                             dict(entry, supported_platforms=['osx' if host != 'osx' else 'linux'])):
            self.assertTrue(attempt(incompatible)['failed'])
        newer, _ = self.prefix_candidate((b'(9,19,0)', b'(9999,0,0)'))
        rejected = attempt(dict(entry, size=len(newer), package_sha256=None), newer)
        self.assertFalse(rejected['installed'])
        self.assertRegex(rejected['failed'][0], '9999|不相容')
        strict = dict(self.entry, minimum_calibre_version=[0, 9, 42])
        self.assertTrue(attempt(strict, self.data)['failed'])
        self.assertEqual(attempt(entry)['installed'], [NAME])

    def test_declaration_mismatch_keeps_old_package(self):
        self.entry['version'] = [0, 3]
        result = self.run_install()
        self.assertIn('版號', result['failed'][0])
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)
        self.assertTrue(Path(result['backups'][0], NAME + '-0.1.zip').exists())

    def test_partial_install_failure_rolls_back_registry_and_package(self):
        before = dict(config['plugins'])
        def fail(path):
            Path(plugin_dir, NAME + '.zip').write_bytes(b'broken')
            config['plugins'] = {}
            raise RuntimeError('模擬安裝失敗')
        with patch('calibre.customize.ui.add_plugin', side_effect=fail):
            result = self.run_install()
        self.assertIn('模擬安裝失敗', result['failed'][0])
        self.assertEqual(dict(config['plugins']), before)
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)
        self.assertTrue(is_disabled(NAME))

    def test_changed_local_package_is_not_overwritten(self):
        self.entry['observed_sha256'] = '0' * 64
        with patch.object(core, 'fetch', side_effect=AssertionError('不可下載')):
            result = self.run_install()
        self.assertIn('已變更', result['failed'][0])

    def test_installed_inventory_reads_identity_sha_without_rescanning(self):
        with patch.object(core, 'payload_digest', side_effect=AssertionError('不應掃描內容')):
            current = core.installed_plugins()[NAME]
        self.assertEqual(current['sha256'], self.old_sha)
        self.assertNotIn('error', current)

    def test_multiple_sources_failure_isolated_without_inventing_binding(self):
        current = {NAME: {'version': [0, 1], 'sha256': self.old_sha,
                          'identity': {'id': 'example.fixture', 'source': SOURCE}}}
        def entries(repo):
            if repo == 'Bad/Repo': raise ValueError('來源離線')
            return [self.entry]
        bindings = {}
        with patch.object(core, 'installed_plugins', return_value=current), patch.object(core, 'release_entries', side_effect=entries):
            result = core.check(['Bad/Repo', 'Example/Plugins'], bindings)
        self.assertEqual(len(result['errors']), 1)
        self.assertFalse(result['rows'][0]['eligible'])
        self.assertEqual(bindings, {})
        self.assertEqual(result['catalog'][0]['source'], SOURCE)

    def test_dialog_and_real_background_check_without_network(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        self.assertEqual(dialog.prefs.get('sources', [core.DEFAULT_REPO]), [core.DEFAULT_REPO])
        self.assertFalse(dialog.restart_button.isEnabled())
        dialog.rows = [dict(self.entry, current=[0, 1], status='可更新', eligible=True)]
        dialog.show_rows()
        dialog.table.item(0, 0).setCheckState(Qt.CheckState.Checked)
        self.assertEqual(dialog.selected()[0]['name'], NAME)
        dialog.start({'mode': 'check', 'sources': []})
        loop = QEventLoop()
        timer = QTimer()
        timer.timeout.connect(lambda: loop.quit() if dialog.process is None else None)
        timer.start(20)
        QTimer.singleShot(15000, loop.quit)
        loop.exec()
        timer.stop()
        self.assertIsNone(dialog.process)
        self.assertIn('檢查完成', dialog.status.text())
        self.assertEqual({e['name'] for e in dialog.rows}, set(core.installed_plugins()))

    def test_same_version_without_backup(self):
        data = package(self.root / 'same.zip', (0, 1))
        entry = dict(self.entry, version=[0, 1], size=len(data), package_sha256=hashlib.sha256(data).hexdigest(),
                     sha256=core.payload_digest(self.root / 'same.zip'), eligible=False, status='same')
        local = core.installed_plugins()[NAME]
        row = core.inventory({NAME: local}, self.bindings, [entry], False)[0]
        folder = self.root / 'backups'
        folder.mkdir()
        original = folder / 'existing.zip'
        original.write_bytes(b'existing')
        result = core.install([dict(row, replace=True)], self.bindings, folder, lambda *a: data, auto_backup=False)
        self.assertEqual(result['installed'], [NAME], result)
        self.assertFalse(result['backups'])
        self.assertEqual(list(folder.iterdir()), [original])
        self.assertEqual(original.read_bytes(), b'existing')

    def test_same_version_manual_checkbox_and_backup(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        data = package(self.root / 'same.zip', (0, 1))
        entry = dict(self.entry, version=[0, 1], size=len(data), package_sha256=hashlib.sha256(data).hexdigest(),
                     sha256=core.payload_digest(self.root / 'same.zip'), eligible=False, status='same')
        local = core.installed_plugins()[NAME]
        dialog.rows = core.inventory({NAME: local}, self.bindings, [entry], False)
        dialog.show_rows()
        dialog.toggle_all(0)
        self.assertEqual(len(dialog.selected()), 1)
        dialog.toggle_all(0)
        self.assertFalse(dialog.selected())
        self.assertFalse(dialog.install_button.isEnabled())
        item = dialog.table.item(0, 0)
        self.assertTrue(item.flags() & Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Checked)
        self.assertTrue(dialog.install_button.isEnabled())
        with patch.object(ui.QMessageBox, 'question', return_value=ui.QMessageBox.StandardButton.Yes), patch.object(dialog, 'start') as start:
            dialog.install_button.click()
        job = start.call_args.args[0]
        self.assertTrue(job['auto_backup'])
        self.assertFalse(job['force'])
        result = core.install(job['entries'], self.bindings, self.root / 'backup', lambda *a: data)
        self.assertEqual(result['installed'], [NAME], result)
        self.assertTrue(result['backups'])

    def test_changed_same_version_direct_update(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        data = package(self.root / 'replacement.zip', (0, 1))
        local = core.installed_plugins()[NAME]
        self.bindings[NAME].update(package_sha256='0' * 64, pending_switch=True)
        entry = dict(self.entry, version=[0, 1], size=len(data), package_sha256=hashlib.sha256(data).hexdigest(),
                     sha256=core.payload_digest(self.root / 'replacement.zip'), eligible=False, status='same',
                     observed_package=local['package_sha256'], observed_binding=dict(self.bindings[NAME]))
        dialog.rows = core.inventory({NAME: local}, self.bindings, [entry], True)
        self.assertEqual(dialog.rows[0]['symbol'], '!')
        dialog.show_rows()
        dialog.toggle_all(0)
        with patch.object(ui.QMessageBox, 'question') as confirm, patch.object(dialog, 'start') as start:
            dialog.install_button.click()
        confirm.assert_not_called()
        job = start.call_args.args[0]
        self.assertTrue(job['auto_backup'])
        result = core.install(job['entries'], self.bindings, self.root / 'backup', lambda *a: data)
        self.assertEqual(result['installed'], [NAME], result)
        self.assertFalse(core.local_changed(core.installed_plugins()[NAME], self.bindings[NAME]))

    def test_legacy_widths_follow_status_and_source(self):
        prefs = ui.hub_preferences()
        previous = prefs.get('main_layout', {})
        self.addCleanup(prefs.__setitem__, 'main_layout', previous)
        prefs['main_layout'] = {'widths': [70, 215, 90, 95, 223, 181, 110, 165]}
        for _ in range(2):
            dialog = ui.UpdaterDialog(None)
            for col, title, width in [(4, 'Status', 181), (5, 'Update source', 223)]:
                self.assertEqual(dialog.table.horizontalHeaderItem(col).text(), ui.tr(title))
                self.assertEqual(dialog.table.columnWidth(col), width)
            dialog.close()

    def test_worker_disabled_backups_override_legacy_batch(self):
        prefs = ui.hub_preferences()
        self.addCleanup(prefs.__setitem__, 'auto_backup', prefs.get('auto_backup', True))
        prefs['auto_backup'] = False
        job, report = self.root / 'job.json', self.root / 'report.json'
        job.write_text(json.dumps(dict(mode='install', entries=[], auto_backup=True)))
        with patch.object(sys, 'argv', ['worker', str(job), str(report)]), patch.object(
                core, 'backup_directory', side_effect=AssertionError('backup requested')), patch.object(
                core, 'install', return_value={'installed': []}) as install:
            core.worker()
        self.assertEqual(json.loads(report.read_bytes()), {'installed': []})
        self.assertFalse(install.call_args.kwargs['auto_backup'])
        self.assertIsNone(install.call_args.args[2])

    def test_gitea_rename_requires_matching_publisher(self):
        mirror = 'gitea:https://example.org/example/plugins'
        bindings = {NAME: dict(self.bindings[NAME], source=mirror)}
        for publisher, allowed in [(SOURCE, True), ('github:other/repo', False)]:
            remote = dict(self.entry, name='Renamed', source=mirror, mode='manifest', identity_source=publisher)
            with patch.object(core, 'release_entries', return_value=[remote]):
                rows = core.check([remote['repo']], bindings)['rows']
            row = next(r for r in rows if r.get('id') == remote['id'])
            self.assertEqual(row['eligible'], allowed)
            self.assertEqual(bool(row.get('rename_to')), allowed)

    def test_renamed_manifest_update(self):
        from calibre.customize.ui import remove_plugin
        name = 'Updated Fixture'
        path = self.root / 'renamed.zip'
        with patch.dict(globals(), NAME=name):
            data = package(path, (0, 2))
        remote = dict(self.entry, name=name, mode='manifest', size=len(data),
                      sha256=core.payload_digest(path), package_sha256=core.digest(path))
        with patch.object(core, 'release_entries', return_value=[remote]):
            rows = core.check([remote['repo']], self.bindings)['rows']
        row = next(r for r in rows if r['name'] == NAME)
        self.assertTrue(row['eligible'])
        self.assertEqual(row['rename_to'], name)
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        dialog.rows = [row]
        dialog.show_rows()
        dialog.table.item(0, 0).setCheckState(Qt.CheckState.Checked)
        with patch.object(dialog, 'start') as start, patch.object(ui.QMessageBox, 'question') as question:
            question.return_value = ui.QMessageBox.StandardButton.No
            dialog.install_selected()
            start.assert_not_called()
            question.return_value = ui.QMessageBox.StandardButton.Yes
            dialog.install_selected()
            job = start.call_args.args[0]
        def install():
            return core.install(job['entries'], self.bindings, self.root / 'backup',
                                get=lambda *args: data, force=job['force'], auto_backup=False)
        import shutil
        settings, nested = self.private_settings()
        migrated = Path(plugin_dir) / 'updated_fixture.json'
        dest = Path(plugin_dir) / name
        self.addCleanup(migrated.unlink, missing_ok=True)
        self.addCleanup(shutil.rmtree, dest, ignore_errors=True)
        migrated.write_bytes(b'existing')
        self.assertTrue(install()['failed'])
        self.assertEqual(migrated.read_bytes(), b'existing')
        migrated.unlink()
        target = Path(plugin_dir) / (name + '.zip')
        target.write_bytes(b'keep')
        try:
            self.assertTrue(install()['failed'])
            self.assertEqual(target.read_bytes(), b'keep')
        finally:
            target.unlink()
        with patch('calibre.customize.ui.add_plugin', side_effect=RuntimeError('install failed')):
            self.assertIn('install failed', str(install()['failed']))
        self.assertIn(NAME, config['plugins'])
        self.assertEqual(core.installed_plugins()[NAME]['version'], [0, 1])
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)
        self.assertFalse(migrated.exists())
        self.assertFalse(dest.exists())
        self.assertEqual(nested.read_bytes(), b'fixture')
        self.assertIn(NAME, self.bindings)
        self.assertNotIn(name, self.bindings)
        result = install()
        self.assertEqual(result['failed'], [])
        self.addCleanup(remove_plugin, name)
        self.assertEqual(result['installed'], [name])
        self.assertTrue(is_disabled(name))
        self.assertNotIn(NAME, config['plugins'])
        self.assertNotIn(NAME, self.bindings)
        self.assertEqual(self.bindings[name]['source'], SOURCE)
        self.assertEqual(migrated.read_bytes(), settings.read_bytes())
        self.assertEqual((dest / 'account/test.bin').read_bytes(), b'fixture')

    def test_status_summary_keeps_details_and_warnings(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, current=[1, 0], version=[1, 0], eligible=False)
        for detail in ('內容相同', '附件相同', '內容相同；來源未提供附件 SHA', '已是最新版',
                       '官方發布資訊已變更', '同版內容不同', '本機檔案已變更'):
            dialog.rows = [dict(base, status=detail)]
            dialog.show_rows()
            cell = dialog.table.item(0, 4)
            self.assertEqual(cell.text(), '已是最新版' if detail.startswith(('內容相同', '附件相同')) else detail)
            self.assertEqual(cell.toolTip(), detail)
            self.assertEqual(dialog.rows[0]['status'], detail)
        dialog.rows = [dict(base, version=[2, 0], status='內容相同')]
        dialog.show_rows()
        self.assertEqual(dialog.table.item(0, 4).text(), '內容相同')

    def test_batch_mixed_selection(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, current=[0, 1], eligible=False, status='same')
        dialog.rows = [dict(base, name='New', eligible=True), dict(base, name='Same', reinstallable=True, manual_replace=True),
                       dict(base, name='Unknown', status='unbound')]
        dialog.show_rows()
        dialog.toggle_all(0)
        self.assertEqual(len(dialog.selected()), 3)
        self.addCleanup(dialog.auto_backup.setChecked, dialog.auto_backup.isChecked())
        dialog.auto_backup.setChecked(False)
        with patch.object(ui.QMessageBox, 'question', return_value=ui.QMessageBox.StandardButton.Yes) as confirm, patch.object(dialog, 'start') as start:
            dialog.install_button.click()
        confirm.assert_not_called()
        self.assertFalse(start.call_args.args[0]['auto_backup'])
        self.assertIn('Unknown', start.call_args.args[0]['skipped'])
        self.assertEqual([x['name'] for x in start.call_args.args[0]['entries']], ['New', 'Same'])

    def double_click_first_row(self, table, col, offset=12, modifiers=Qt.KeyboardModifier.NoModifier):
        from qt.core import QMouseEvent, QEvent, QPointF
        left = Qt.MouseButton.LeftButton
        rect = table.visualItemRect(table.item(0, col))
        pos = QPointF(rect.left() + offset if offset > 0 else rect.right() + offset, rect.center().y())
        for kind in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease,
                     QEvent.Type.MouseButtonDblClick, QEvent.Type.MouseButtonRelease):
            buttons = Qt.MouseButton.NoButton if kind == QEvent.Type.MouseButtonRelease else left
            app.sendEvent(table.viewport(), QMouseEvent(kind, pos, pos, left, buttons, modifiers))

    def test_double_click_checkbox_space_and_name(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        dialog.show()
        app.processEvents()
        table = dialog.table
        item = table.item(0, 0)
        for col, offset in [(0, 8), (0, -6), (2, 12), (0, 8)]:
            before = item.checkState()
            self.double_click_first_row(table, col, offset)
            self.assertNotEqual(before, item.checkState(), (col, offset))

    def test_double_click_name_opens_sorted_plugin_and_ctrl_copies_without_checking(self):
        gui = ui.QDialog()
        dialog = ui.UpdaterDialog(gui)
        self.addCleanup(dialog.close)
        base = dict(self.entry, current=[0, 1], status='可更新', eligible=True)
        dialog.rows = [dict(base, name='Zulu'), base]
        dialog.show_rows()
        dialog.table.setColumnWidth(1, 50)
        dialog.header_clicked(1)
        dialog.show()
        app.processEvents()
        self.assertEqual(dialog.table.item(0, 1).text(), NAME)
        self.assertIn('Ctrl', dialog.table.item(0, 1).toolTip())
        dialog.table.item(0, 0).setCheckState(Qt.CheckState.Checked)
        before = dialog.selected()
        fixture = ui.find_plugin(NAME)
        with (patch.object(fixture, 'is_customizable', return_value=True),
              patch.object(fixture, 'actual_iaction_plugin_loaded', True, create=True),
              patch.object(fixture, 'do_user_config') as configure,
              patch.object(ui, 'QApplication') as application, patch.object(ui, 'info_dialog') as info):
            self.double_click_first_row(dialog.table, 1)
            configure.assert_called_once_with(gui)
            application.clipboard.assert_not_called()
            self.double_click_first_row(dialog.table, 1, modifiers=Qt.KeyboardModifier.ControlModifier)
            application.clipboard().setText.assert_called_once_with(NAME)
            info.assert_not_called()
            configure.assert_called_once()
        self.assertEqual(dialog.selected(), before)

    def test_double_click_name_unavailable_busy_or_error(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        dialog.rows = [dict(self.entry, current=[0, 1], status='可更新', eligible=True)]
        dialog.show_rows()
        before = dialog.selected()
        fixture = ui.find_plugin(NAME)
        with (patch.object(ui, 'info_dialog') as info, patch.object(ui, 'error_dialog') as error,
              patch.object(fixture, 'is_customizable', return_value=False) as customizable,
              patch.object(fixture, 'do_user_config', side_effect=ValueError('failed')) as configure):
            dialog.process = object()
            dialog.table.cellDoubleClicked.emit(0, 1)
            dialog.process = None
            info.assert_not_called()
            customizable.assert_not_called()
            dialog.table.cellDoubleClicked.emit(0, 1)
            self.assertIn('沒有可設定的選項', info.call_args.args[2])
            customizable.return_value = True
            dialog.table.cellDoubleClicked.emit(0, 1)
            self.assertIn('重新啟動', info.call_args.args[2])
            with patch.object(fixture, 'actual_iaction_plugin_loaded', True, create=True):
                dialog.pending_restart.add(NAME)
                dialog.table.cellDoubleClicked.emit(0, 1)
                dialog.pending_restart.clear()
                configure.assert_not_called()
                dialog.table.cellDoubleClicked.emit(0, 1)
                self.assertEqual(error.call_args.kwargs['det_msg'], 'failed')
            dialog.rows[0]['installed'] = False
            dialog.table.cellDoubleClicked.emit(0, 1)
            self.assertEqual(info.call_args.args[2], ui.tr('Not installed'))
            configure.assert_called_once()
        self.assertEqual(dialog.selected(), before)

    def test_remove_checked_plugins(self):
        settings, nested = self.private_settings()
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        self.assertFalse(dialog.remove_button.isEnabled())
        dialog.toggle_all(0)
        with patch.object(ui.QMessageBox, 'exec', side_effect=[ui.QMessageBox.StandardButton.No,
                          ui.QMessageBox.StandardButton.Yes]), patch.object(dialog, 'start') as start:
            dialog.remove_button.click()
            start.assert_not_called()
            dialog.remove_button.click()
        job = start.call_args.args[0]
        self.assertEqual(job['mode'], 'remove')
        self.assertNotIn('Plugin Hub', [e['name'] for e in job['entries']])
        entry = next(e for e in job['entries'] if e['name'] == NAME)
        prefs = {'bindings': self.bindings}
        result = core.remove_selected([dict(entry, local_package='changed')], prefs, self.root)
        self.assertTrue(result['failed'])
        self.assertIn(NAME, config['plugins'])
        with patch('shutil.copyfile', side_effect=OSError('backup failed')):
            self.assertTrue(core.remove_selected([entry], prefs, self.root)['failed'])
        self.assertIn(NAME, config['plugins'])
        result = core.remove_selected([entry], prefs, self.root)
        self.assertEqual(result['removed'], [NAME], result)
        saved = Path(result['backups'][0]) / 'settings/plugins'
        self.assertEqual((saved / settings.name).read_bytes(), settings.read_bytes())
        self.assertEqual((saved / NAME / 'account/test.bin').read_bytes(), b'fixture')
        self.assertNotIn(NAME, config['plugins'])
        self.assertNotIn(NAME, prefs['bindings'])
        self.assertEqual(core.digest(Path(result['backups'][0]) / (NAME + '.zip')), self.old_package_sha)

    def test_two_installs_without_restart(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        names = ['Hub Continuous A', 'Hub Continuous B']
        dialog.catalog = [dict(self.entry, name=n, installed=False) for n in names]
        def wait():
            loop = QEventLoop()
            timer = QTimer(loop)
            timer.timeout.connect(lambda: loop.quit() if dialog.process is None else None)
            timer.start(20)
            QTimer.singleShot(15000, loop.quit)
            loop.exec()
            self.assertIsNone(dialog.process)
        for index, name in enumerate(names):
            path = self.root / (name + '.zip')
            with patch.dict(globals(), NAME=name):
                package(path, (1, 0))
            with patch.object(ui.QFileDialog, 'getOpenFileNames', return_value=([str(path)], '')), patch.object(
                    ui.QMessageBox, 'question', return_value=ui.QMessageBox.StandardButton.Yes):
                dialog.files_button.click()
            wait()
            self.assertEqual({e['name'] for e in dialog.catalog if e['installed']},
                             set(names[:index+1]), dialog.status.text() + dialog.details.toPlainText())
            self.assertTrue(dialog.restart_button.isEnabled())
            self.assertTrue(dialog.files_button.isEnabled())
        with patch.object(dialog, 'start') as start:
            dialog.check()
            start.assert_called_once()
        dialog.start({'mode': 'remove', 'entries': [r for r in dialog.rows if r['name'] in names]})
        wait()
        self.assertFalse(any(e['installed'] for e in dialog.catalog))

    def test_wrapped_single_release(self):
        repo = 'Example/Plugins'
        path = self.root / 'wrapped.zip'
        with ZipFile(self.root / 'new.zip') as source, ZipFile(path, 'w') as target:
            target.writestr('plugin/__init__.py', source.read('__init__.py'))
        data = path.read_bytes()
        asset = dict(name='wrapped.zip', size=len(data), digest='sha256:' + core.digest(path),
                     browser_download_url=self.entry['url'])
        entry = core.inspect_release_zip(repo, dict(assets=[asset]), lambda *_: data)[0]
        entry.update(observed_sha256=self.old_sha, replace=True)
        self.assertEqual(entry['version'], [0, 2])
        result = core.install([entry], self.bindings, self.root / 'backup', lambda *_: data, force=True)
        self.assertEqual(result['installed'], [NAME], result)
        record = self.bindings[NAME]
        self.assertEqual(record['upstream_sha256'], core.digest(path))
        self.assertNotEqual(record['upstream_sha256'], record['package_sha256'])
        self.assertEqual(record['package_sha256'], core.digest(Path(plugin_dir) / (NAME + '.zip')))

    def test_no_backup_local_install_and_removal(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        self.addCleanup(dialog.auto_backup.setChecked, dialog.auto_backup.isChecked())
        dialog.auto_backup.setChecked(False)
        paths = [str(self.root / 'new.zip')]
        with patch.object(ui.QFileDialog, 'getOpenFileNames', return_value=(paths, '')), patch.object(
                ui.QMessageBox, 'question', return_value=ui.QMessageBox.StandardButton.Yes), patch.object(dialog, 'start') as start:
            dialog.files_button.click()
        job = start.call_args.args[0]
        self.assertFalse(job['auto_backup'])
        backup = self.root / 'disabled'
        result = core.install_files(job['files'], self.bindings, backup, auto_backup=job['auto_backup'])
        self.assertEqual(result['installed'], [NAME], result)
        self.assertFalse(result['backups'])
        self.assertFalse(backup.exists())
        local = core.installed_plugins()[NAME]
        item = dict(name=NAME, local_package=local['package_sha256'])
        with patch.object(dialog, 'selected', return_value=[item]), patch.object(
                ui.QMessageBox, 'exec', return_value=ui.QMessageBox.StandardButton.Yes), patch.object(dialog, 'start') as start:
            dialog.remove_selected()
        job = start.call_args.args[0]
        self.assertFalse(job['auto_backup'])
        result = core.remove_selected(job['entries'], {'bindings': self.bindings}, None)
        self.assertEqual(result['removed'], [NAME], result)
        self.assertFalse(result['backups'])

    def test_local_zip_batch(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        bad = self.root / 'bad.zip'
        bad.write_bytes(b'not zip')
        paths = [str(bad), str(self.root / 'new.zip')]
        with patch.object(ui.QFileDialog, 'getOpenFileNames', return_value=(paths, '')), patch.object(
                ui.QMessageBox, 'question', return_value=ui.QMessageBox.StandardButton.Yes), patch.object(dialog, 'start') as start:
            dialog.files_button.click()
        job = start.call_args.args[0]
        self.assertEqual(job['mode'], 'files')
        result = core.install_files(job['files'], self.bindings, self.root / 'backup')
        self.assertEqual(result['installed'], [NAME], result)
        self.assertEqual(len(result['failed']), 1)
        self.assertTrue(result['backups'])
        self.assertEqual(self.bindings[NAME]['installed_from']['source'], 'local:file')
        self.assertEqual(self.bindings[NAME]['source'], SOURCE)
        self.assertTrue(self.bindings[NAME]['pending_switch'])

    def test_header_toggles_all_selectable_rows(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, current=[0, 1], status='可更新', eligible=True)
        dialog.rows = [base, dict(base), dict(base, current=None, installed=False)]
        dialog.show_rows()
        header = dialog.table.horizontalHeader()
        self.assertEqual(dialog.table.horizontalHeaderItem(0).text(), '全選')
        header.sectionClicked.emit(0)
        self.assertEqual(len(dialog.selected()), 2)
        header.sectionClicked.emit(0)
        self.assertEqual(dialog.selected(), [])
        dialog.table.item(0, 0).setCheckState(Qt.CheckState.Checked)
        header.sectionClicked.emit(0)
        self.assertEqual(len(dialog.selected()), 2)
        header.sectionClicked.emit(1)
        self.assertEqual(len(dialog.selected()), 2)

    def test_native_preferences_entry_has_no_toolbar_action(self):
        from calibre.customize import InterfaceActionBase, PreferencesPlugin
        from calibre.customize.ui import preferences_plugins
        from calibre.gui2.preferences import AbortInitialize
        from qt.core import QWidget
        self.assertIsInstance(plugin, PreferencesPlugin)
        self.assertNotIsInstance(plugin, InterfaceActionBase)
        entry = next(p for p in preferences_plugins() if p.name == 'Plugin Hub')
        self.assertEqual(entry.category, 'Advanced')
        self.assertEqual(entry.gui_name, '外掛中心')
        parent = QWidget()
        widget = entry.create_widget(parent)
        widget.genesis(parent)
        with patch.object(ui.UpdaterDialog, 'exec', return_value=0) as execute:
            with self.assertRaises(AbortInitialize):
                widget.initialize()
        execute.assert_called_once()
        parent.close()

    def test_sort_keeps_checked_plugin_identity_and_numeric_versions(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, status='可更新', eligible=True)
        dialog.rows = [dict(base, name='Zulu', current=[1, 2], version=[1, 2]),
                       dict(base, name='Alpha', current=[1, 10], version=[1, 10])]
        dialog.show_rows()
        dialog.table.item(0, 0).setCheckState(Qt.CheckState.Checked)
        header = dialog.table.horizontalHeader()
        header.sectionClicked.emit(1)
        self.assertEqual(dialog.table.item(0, 1).text(), 'Alpha')
        self.assertEqual(dialog.selected()[0]['name'], 'Zulu')
        header.sectionClicked.emit(1)
        self.assertEqual(dialog.table.item(0, 1).text(), 'Zulu')
        header.sectionClicked.emit(2)
        self.assertEqual(dialog.table.item(0, 2).text(), '1.2')
        header.sectionClicked.emit(2)
        self.assertEqual(dialog.table.item(0, 2).text(), '1.10')
        self.assertEqual(dialog.selected()[0]['name'], 'Zulu')
        header.sectionClicked.emit(0)
        self.assertEqual(len(dialog.selected()), 2)
        header.sectionClicked.emit(0)
        self.assertEqual(dialog.selected(), [])

    def test_install_completion_only_refreshes_successful_rows(self):
        from types import SimpleNamespace
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, status='可更新', eligible=True, current=[0, 1])
        dialog.rows = [dict(base, name='Zulu', id='example.zulu'),
                       dict(base, name='Alpha', id='example.alpha')]
        dialog.show_rows()
        dialog.table.item(0, 0).setCheckState(Qt.CheckState.Checked)
        dialog.table.item(1, 0).setCheckState(Qt.CheckState.Checked)
        dialog.header_clicked(1)
        dialog.pending_entries = [dialog.rows[0]]
        dialog.mode = 'install'
        dialog.report = self.root / 'result.json'
        dialog.report.write_text(json.dumps({'installed': ['Zulu'], 'failed': [], 'backups': []}), encoding='utf-8')
        dialog.process = SimpleNamespace(deleteLater=lambda: None)
        dialog.temporary = tempfile.TemporaryDirectory(dir=ROOT / 'dist')
        dialog.finished(0, None)
        self.assertEqual(dialog.table.rowCount(), 2)
        self.assertEqual(dialog.rows[0]['current'], [0, 2])
        self.assertEqual(dialog.rows[0]['status'], '已更新（待重新啟動）')
        self.assertEqual(dialog.rows[1]['current'], [0, 1])
        self.assertEqual(dialog.rows[1]['status'], '可更新')
        self.assertEqual([e['name'] for e in dialog.selected()], ['Alpha'])
        self.assertEqual(dialog.table.item(0, 1).text(), 'Alpha')
        self.assertTrue(dialog.restart_button.isEnabled())

    def test_backup_directory_setting_is_saved_and_opened_consistently(self):
        from calibre.utils.config import JSONConfig
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        previous = dialog.prefs.get('backup_dir')
        self.addCleanup(lambda: dialog.prefs.__setitem__('backup_dir', previous))
        folder = self.root / 'chosen-backups'
        with patch.object(ui.QFileDialog, 'getExistingDirectory', return_value=str(folder)):
            dialog.choose_backup_directory()
        persisted = JSONConfig('plugins/plugin_hub')
        self.assertEqual(core.backup_directory(persisted, config_dir), folder)
        self.assertEqual(dialog.backup_settings_button.toolTip(), str(folder))
        with patch.object(ui, 'open_local_file') as open_folder:
            dialog.open_backups()
        open_folder.assert_called_once_with(str(folder))
        with patch.object(ui.QFileDialog, 'getExistingDirectory', return_value=''):
            dialog.choose_backup_directory()
        self.assertEqual(dialog.prefs['backup_dir'], str(folder))

    def test_checked_items_force_same_version_and_downgrade(self):
        for target in [(0, 1), (0, 0)]:
            with self.subTest(version=target):
                data = package(self.root / 'force.zip', target)
                candidate = dict(self.entry, replace=True, version=list(target), size=len(data),
                                 sha256=core.payload_digest(self.root / 'force.zip'),
                                 package_sha256=hashlib.sha256(data).hexdigest())
                bindings = {NAME: {'id': 'another.fixture', 'source': 'github:another/repo'}}
                result = core.install([candidate], bindings, self.root / 'forced-backups',
                                      get=lambda *args: data, force=True)
                self.assertEqual(result['installed'], [NAME], result)
                self.assertEqual(bindings[NAME]['source'], SOURCE)
                # Restore the baseline before testing the next forced operation.
                add_plugin(str(self.root / 'old.zip'))
                disable_plugin(NAME)

    def test_force_does_not_bypass_download_hash_validation(self):
        result = core.install([self.entry], self.bindings, self.root / 'forced-backups',
                              get=lambda *args: b'wrong', force=True)
        self.assertEqual(result['installed'], [])
        self.assertIn('SHA-256', result['failed'][0])
        incompatible = dict(self.entry, minimum_calibre_version=[9999, 0])
        result = core.install([incompatible], self.bindings, self.root / 'forced-backups',
                              get=lambda *args: self.fail('不相容項目不應下載'), force=True)
        self.assertEqual(result['installed'], [])
        self.assertIn('不相容', result['failed'][0])

    def test_batch_only_sends_eligible_updates(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, current=[0, 1])
        dialog.rows = [dict(base, name='Newer', eligible=True, status='可更新'),
                       dict(base, name='Same', eligible=False, status='內容相同')]
        dialog.show_rows()
        dialog.toggle_all(0)
        with patch.object(ui.QMessageBox, 'question', return_value=ui.QMessageBox.StandardButton.Yes), patch.object(dialog, 'start') as start:
            dialog.install_selected()
        self.assertFalse(start.call_args.args[0]['force'])
        self.assertEqual([e['name'] for e in start.call_args.args[0]['entries']], ['Newer'])

    def prefix_candidate(self, change=None):
        incoming = self.root / 'upstream.zip'
        with ZipFile(self.root / 'new.zip') as original, ZipFile(incoming, 'w') as archive:
            for name in original.namelist():
                if name == core.IDENTITY:
                    continue
                data = original.read(name)
                if change and name == '__init__.py':
                    data = data.replace(*change)
                archive.writestr(name, data)
        return incoming.read_bytes(), dict(self.entry, mode='prefixed', sha256=None,
                                          minimum_calibre_version=None, supported_platforms=None,
                                          size=incoming.stat().st_size, package_sha256=core.digest(incoming))

    def test_prefixed_zip_without_identity_is_verified_and_recorded(self):
        data, entry = self.prefix_candidate()
        result = core.install([entry], self.bindings, self.root / 'upstream-backups', get=lambda *args: data)
        self.assertEqual(result['installed'], [NAME], result)
        self.assertIsNone(core.identity(Path(plugin_dir) / (NAME + '.zip')))
        self.assertEqual(self.bindings[NAME]['package_sha256'], entry['package_sha256'])
        self.assertEqual(self.bindings[NAME]['accepted_sha256'], core.payload_digest(Path(plugin_dir) / (NAME + '.zip')))

    def test_prefixed_download_still_checks_name_and_actual_compatibility(self):
        for change in [(NAME.encode(), b'Another Fixture'), (b'(9,19,0)', b'(9999,0)')]:
            with self.subTest(change=change):
                data, entry = self.prefix_candidate(change)
                result = core.install([entry], self.bindings, self.root / 'upstream-backups', get=lambda *args: data, force=True)
                self.assertEqual(result['installed'], [])
                self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)

    def test_missing_upstream_digest_is_explicit_before_install(self):
        data, entry = self.prefix_candidate()
        entry['package_sha256'] = None
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        dialog.rows = [dict(entry, current=[0, 1], eligible=True, status='可更新；來源未提供附件 SHA')]
        dialog.show_rows()
        dialog.toggle_all(0)
        with patch.object(dialog, 'start') as start:
            dialog.install_selected()
        self.assertIn('未提供附件 SHA', start.call_args.args[0]['entries'][0]['status'])
        result = core.install([entry], self.bindings, self.root / 'upstream-backups', get=lambda *args: data, force=True)
        self.assertEqual(result['installed'], [NAME], result)
        self.assertEqual(self.bindings[NAME]['package_sha256'], hashlib.sha256(data).hexdigest())

    def test_same_name_from_two_sources_cannot_be_selected_together(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, current=[0, 1], status='可更新', eligible=True)
        dialog.rows = [base, dict(base, id='upstream.fixture', source='github:another/plugins', repo='Another/Plugins')]
        dialog.show_rows()
        dialog.toggle_all(0)
        with patch.object(ui, 'error_dialog') as error, patch.object(dialog, 'start') as start:
            dialog.install_selected()
        self.assertIn('只能勾選一個來源', error.call_args.args[2])
        start.assert_not_called()

    def test_double_click_source_opens_correct_repo_after_sorting(self):
        dialog = ui.UpdaterDialog(None)
        self.addCleanup(dialog.close)
        base = dict(self.entry, current=[0, 1], status='可更新', eligible=True)
        dialog.rows = [dict(base, name='Zulu', repo='Example/Zulu'),
                       dict(base, name='Alpha', repo='Example/Alpha')]
        dialog.show_rows()
        dialog.header_clicked(1)
        with patch.object(ui, 'open_url') as open_browser, patch.object(ui, 'info_dialog'):
            dialog.table.cellDoubleClicked.emit(0, 5)
            self.assertEqual(open_browser.call_args.args[0].toString(), 'https://github.com/Example/Alpha')
            dialog.table.cellDoubleClicked.emit(1, 5)
            self.assertEqual(open_browser.call_args.args[0].toString(), 'https://github.com/Example/Zulu')
            dialog.table.cellDoubleClicked.emit(0, 1)
            self.assertEqual(open_browser.call_count, 2)

    def test_single_release_installs_original_zip_and_saves_asset_id(self):
        for stamp in [True, False]:
            with self.subTest(has_digest=stamp):
                data, entry = self.prefix_candidate()
                entry.update(mode='single', asset_id=1234, replace=True)
                if not stamp:
                    entry['package_sha256'] = None
                result = core.install([entry], self.bindings, self.root / 'single-backups', get=lambda *args: data, force=True)
                self.assertEqual(result['installed'], [NAME], result)
                self.assertEqual(self.bindings[NAME]['asset_id'], 1234)
                self.assertEqual(self.bindings[NAME]['package_sha256'], hashlib.sha256(data).hexdigest())
                add_plugin(str(self.root / 'old.zip'))
                disable_plugin(NAME)

    def test_single_release_import_failure_keeps_old_plugin_and_backup(self):
        data, entry = self.prefix_candidate()
        incoming = self.root / 'broken-upstream.zip'
        with ZipFile(self.root / 'upstream.zip') as original, ZipFile(incoming, 'w') as archive:
            for name in original.namelist():
                body = original.read(name)
                if name == '__init__.py':
                    body = b'import nonexistent_upstream_dependency\n' + body
                archive.writestr(name, body)
        data = incoming.read_bytes()
        entry.update(mode='single', size=len(data), package_sha256=hashlib.sha256(data).hexdigest())
        result = core.install([entry], self.bindings, self.root / 'single-backups', get=lambda *args: data, force=True)
        self.assertEqual(result['installed'], [])
        self.assertEqual(core.digest(Path(plugin_dir) / (NAME + '.zip')), self.old_package_sha)
        self.assertTrue(Path(result['backups'][0], NAME + '-0.1.zip').exists())

    def test_reinstall_preserves_user_sources_including_empty_list(self):
        from calibre.utils.config import JSONConfig
        preferences = JSONConfig('plugins/plugin_hub')
        existed = 'sources' in preferences
        previous = preferences.get('sources')
        try:
            for sources in [['https://github.com/Example/MyPlugins', 'https://github.com/Another/Source'], []]:
                preferences['sources'] = sources
                add_plugin(str(ROOT / 'dist/Plugin Hub.zip'))
                self.assertEqual(JSONConfig('plugins/plugin_hub')['sources'], sources)
        finally:
            if existed:
                preferences['sources'] = previous
            else:
                del preferences['sources']

    def test_self_update_in_separate_worker_preserves_running_module(self):
        original = ROOT / 'dist/Plugin Hub.zip'
        incoming = self.root / 'updater-next.zip'
        next_version = (plugin.version[0] + 1, 0)
        with ZipFile(original) as src, ZipFile(incoming, 'w') as dst:
            for name in src.namelist():
                if name == core.IDENTITY:
                    continue
                data = src.read(name)
                if name == '__init__.py':
                    data = data.replace(('version = ' + repr(tuple(plugin.version))).encode(),
                                        ('version = ' + repr(next_version)).encode())
                dst.writestr(name, data)
        stamp = core.identity(original)
        stamp['sha256'] = core.payload_digest(incoming)
        with ZipFile(incoming, 'a') as dst:
            dst.writestr(core.IDENTITY, json.dumps(stamp))
        name = 'Plugin Hub'
        old = core.installed_plugins()[name]
        entry = dict(self.entry, name=name, id=stamp['id'], source=stamp['source'], version=list(next_version),
                     sha256=stamp['sha256'], package_sha256=core.digest(incoming),
                     size=incoming.stat().st_size, observed_sha256=old['sha256'])
        job = self.root / 'self-job.json'; report = self.root / 'self-result.json'
        job.write_text(json.dumps({'mode': 'install', 'entries': [entry]}), encoding='utf-8')
        from calibre.utils.config import JSONConfig
        preferences = JSONConfig('plugins/plugin_hub')
        previous_backup = preferences.get('backup_dir')
        custom_backup = self.root / 'custom-self-backup'
        preferences['backup_dir'] = str(custom_backup)
        script = '''import sys
from pathlib import Path
import calibre.customize.ui
from calibre_plugins.plugin_hub import core
original_install=core.install
data=Path(sys.argv[-3]).read_bytes()
core.install=lambda entries,bindings,backup,force=False,auto_backup=True,original_install=original_install,data=data: original_install(entries,bindings,backup,get=lambda *args:data,force=force,auto_backup=auto_backup)
core.worker()
'''
        try:
            completed = subprocess.run(['calibre-debug', '-c', script, str(incoming), str(job), str(report)],
                                       capture_output=True, timeout=30, env=os.environ.copy())
            self.assertEqual(completed.returncode, 0, completed.stderr)
            result = json.loads(report.read_text(encoding='utf-8'))
            self.assertIn('installed', result, result)
            self.assertEqual(result['installed'], [name], result)
            self.assertTrue(Path(result['backups'][0], name + '-' + '.'.join(map(str, plugin.version)) + '.zip').is_file())
            self.assertEqual(Path(result['backups'][0]).parent, custom_backup)
            self.assertEqual(core.digest(Path(plugin_dir) / (name + '.zip')), entry['package_sha256'])
            from types import SimpleNamespace
            dialog = ui.UpdaterDialog(None)
            dialog.mode, dialog.report = 'install', report
            dialog.process = SimpleNamespace(deleteLater=lambda: None)
            dialog.temporary = tempfile.TemporaryDirectory(dir=ROOT / 'dist')
            dialog.finished(0, None)
            self.assertTrue(dialog.restart_required)
            self.assertIn(name, dialog.pending_restart)
            self.assertTrue(dialog.restart_button.isEnabled())
            self.assertEqual(dialog.prefs['bindings'][name]['accepted_sha256'], stamp['sha256'])
            from unittest.mock import Mock
            dialog.gui = SimpleNamespace(quit=Mock())
            dialog.restart_button.click()
            dialog.gui.quit.assert_called_once_with(restart=True)
            self.assertIn('重新啟動', dialog.status.text())
            dialog.close()
        finally:
            preferences['backup_dir'] = previous_backup
            add_plugin(str(original))


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
