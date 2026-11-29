from calibre_plugins.plugin_backup.i18n import _ as tr
import json
import tempfile
from datetime import datetime
from pathlib import Path

from calibre.gui2 import error_dialog, gprefs
from calibre.gui2.actions import InterfaceAction
from calibre.utils.config import prefs
from calibre.utils.ipc.launch import Worker
from qt.core import (QApplication, QCheckBox, QDialog, QDialogButtonBox, QEvent, QFileDialog, QHBoxLayout,
                     QLabel, QPlainTextEdit, QProcess, QProgressBar, QPushButton,
                     QObject, QTableWidget, QTableWidgetItem, Qt, QVBoxLayout)

from .core import inspect_backup, installed_plugins


def version_text(version):
    return '.'.join(map(str, version)) if version else tr('Unknown / failed to load')


class ImportDialog(QDialog):
    def __init__(self, parent, manifest, installed):
        super().__init__(parent)
        self.setWindowTitle(tr('Confirm plugin import'))
        self.resize(760, 480)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr('The following plugins will be installed and their enabled states restored. Existing plugins with the same names will be overwritten; others are retained.'), self))
        entries = manifest['plugins']
        table = QTableWidget(len(entries), 4, self)
        table.setHorizontalHeaderLabels([tr('Plugin'), tr('Backup version'), tr('Current version'), tr('Action')])
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        for row, entry in enumerate(entries):
            current = installed.get(entry['name'])
            action = tr('Overwrite')
            if current is None:
                action = tr('Add')
            elif entry['version'] and current['version'] and tuple(entry['version']) < tuple(current['version']):
                action = tr('Overwrite (downgrade)')
            for col, value in enumerate((entry['name'], version_text(entry['version']),
                                         version_text(current['version']) if current else tr('Not installed'), action)):
                table.setItem(row, col, QTableWidgetItem(value))
        table.horizontalHeader().setStretchLastSection(True)
        table.resizeColumnsToContents()
        layout.addWidget(table)
        self.settings = QCheckBox(tr("Restore settings too (overwrite current settings; keep this computer's library locations)"), self)
        self.settings.setEnabled('settings' in manifest)
        layout.addWidget(self.settings)
        layout.addWidget(QLabel(tr('This backup contains settings that can be restored.') if 'settings' in manifest else tr('This backup contains no settings.'), self))
        note = QLabel(tr('Restart calibre after import. Import only plugin backups you trust.'), self)
        note.setWordWrap(True)
        layout.addWidget(note)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel, self)
        self.import_button = buttons.addButton(tr('Import {value0} plugins').format(value0=len(entries)), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class BackupDialog(QDialog):
    def __init__(self, gui):
        super().__init__(gui)
        self.gui = gui
        self.process = None
        self.temporary = None
        self.output = b''
        self.setWindowTitle(tr('Plugin backup and restore'))
        self.resize(720, 600)
        layout = QVBoxLayout(self)
        self.heading = QLabel(self)
        layout.addWidget(self.heading)
        self.table = QTableWidget(0, 4, self)
        self.table.setHorizontalHeaderLabels([tr('Select all'), tr('Third-party plugin'), tr('Version'), tr('Status')])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionsClickable(True)
        self.table.horizontalHeader().sectionClicked.connect(self.toggle_all)
        self.table.horizontalHeaderItem(0).setToolTip(tr('Click to select all; click again to deselect all'))
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.include_settings = QCheckBox(tr('Include settings (selected export: selected plugins; export all: all settings)'), self)
        layout.addWidget(self.include_settings)
        note = QLabel(tr('Selected exports include only identifiable dedicated settings. Use a full backup for shared or dynamic settings paths. Settings may contain accounts or API keys; store safely. Libraries and book files are not included.'), self)
        note.setWordWrap(True)
        layout.addWidget(note)
        self.selected_button = QPushButton(tr('Export selected'), self)
        self.selected_button.clicked.connect(lambda: self.export_plugins(selected=True))
        row = QHBoxLayout()
        row.addWidget(self.selected_button)
        self.export_button = QPushButton(tr('Export all'), self)
        self.import_button = QPushButton(tr('Import backup'), self)
        self.export_button.clicked.connect(self.export_plugins)
        self.import_button.clicked.connect(self.import_plugins)
        row.addWidget(self.export_button)
        layout.addLayout(row)
        layout.addWidget(self.import_button)
        self.progress = QProgressBar(self)
        self.progress.hide()
        layout.addWidget(self.progress)
        self.status = QLabel(tr('Ready.'), self)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.details = QPlainTextEdit(self)
        self.details.setReadOnly(True)
        self.details.setMaximumHeight(130)
        self.details.hide()
        layout.addWidget(self.details)
        footer = QHBoxLayout()
        self.restart_button = QPushButton(tr('Restart calibre'), self)
        self.restart_button.hide()
        self.restart_button.clicked.connect(lambda: self.gui.quit(restart=True))
        self.close_button = QPushButton(tr('Close'), self)
        self.close_button.clicked.connect(self.reject)
        footer.addWidget(self.restart_button)
        footer.addStretch()
        footer.addWidget(self.close_button)
        layout.addLayout(footer)
        self.refresh()

    def toggle_all(self, column):
        if column != 0 or self.process is not None:
            return
        checked = all(self.table.item(row, 0).checkState() == Qt.CheckState.Checked
                      for row in range(self.table.rowCount()))
        state = Qt.CheckState.Unchecked if checked else Qt.CheckState.Checked
        for row in range(self.table.rowCount()):
            self.table.item(row, 0).setCheckState(state)

    def refresh(self):
        self.plugins = installed_plugins()
        self.heading.setText(tr('{value0} third-party plugins installed (including disabled or failed plugins).').format(value0=len(self.plugins)))
        self.table.setRowCount(len(self.plugins))
        for row, plugin in enumerate(self.plugins):
            item = QTableWidgetItem()
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            self.table.setItem(row, 0, item)
            for col, value in enumerate((plugin['name'], version_text(plugin['version']), tr('Enabled') if plugin['enabled'] else tr('Disabled'))):
                self.table.setItem(row, col + 1, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()

    def export_plugins(self, checked=False, selected=False):
        names = [p['name'] for row, p in enumerate(self.plugins)
                 if self.table.item(row, 0).checkState() == Qt.CheckState.Checked] if selected else None
        if selected and not names:
            self.status.setText(tr('Select plugins to export first.'))
            return
        if not self.plugins:
            self.status.setText(tr('No third-party plugins are available to export.'))
            return
        filename, _ = QFileDialog.getSaveFileName(self, tr('Export plugin backup'),
            'calibre-plugins-' + datetime.now().strftime('%Y%m%d-%H%M%S') + '.zip', tr('ZIP backups (*.zip)'))
        if filename:
            self.start_worker('export', filename, self.include_settings.isChecked(), names)

    def import_plugins(self):
        filename, _ = QFileDialog.getOpenFileName(self, tr('Choose plugin backup'), '', tr('ZIP backups (*.zip)'))
        if not filename:
            return
        try:
            manifest = inspect_backup(filename)
            confirm = ImportDialog(self, manifest, {p['name']: p for p in self.plugins})
            if confirm.exec() == QDialog.DialogCode.Accepted:
                self.start_worker('import', filename, confirm.settings.isChecked())
        except Exception as error:
            error_dialog(self, tr('Cannot import'), tr('Backup validation failed.'), det_msg=str(error), show=True)

    def set_busy(self, busy):
        self.table.setEnabled(not busy)
        self.selected_button.setEnabled(not busy)
        self.export_button.setEnabled(not busy)
        self.import_button.setEnabled(not busy)
        self.include_settings.setEnabled(not busy)
        self.close_button.setEnabled(not busy)
        self.restart_button.setEnabled(not busy)
        self.progress.setVisible(busy)

    def start_worker(self, mode, filename, include_settings, names=None):
        if self.process is not None:
            return
        self.mode, self.filename = mode, filename
        self.temporary = tempfile.TemporaryDirectory(prefix='calibre-plugin-backup-')
        self.report = Path(self.temporary.name) / 'result.json'
        self.output = b''
        self.details.clear()
        self.details.hide()
        self.set_busy(True)
        self.progress.setRange(0, 0)
        self.status.setText(tr('Preparing…'))
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read_progress)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.process_error)
        worker = Worker()
        worker.exe_name = 'calibre-debug'
        executable = worker.executable
        command = [executable] if isinstance(executable, str) else list(executable)
        self.process.start(command[0], command[1:] + ['-c',
            'import calibre.customize.ui; from calibre_plugins.plugin_backup.core import worker; worker()',
            mode, filename, str(self.report), '1' if include_settings else '0', json.dumps(names)])

    def read_progress(self):
        self.output += bytes(self.process.readAllStandardOutput())
        lines = self.output.split(b'\n')
        self.output = lines.pop()[-8192:]
        for line in lines:
            if line.startswith(b'PLUGIN_BACKUP_PROGRESS '):
                try:
                    done, total, name = json.loads(line.split(b' ', 1)[1])
                    self.progress.setRange(0, total)
                    self.progress.setValue(done)
                    self.status.setText(f'{done} / {total}　{name}')
                except (ValueError, TypeError):
                    pass

    def process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.finished(-1)

    def finished(self, code, *args):
        if self.process is None:
            return
        try:
            if code != 0 or not self.report.is_file():
                raise RuntimeError(tr('The background job did not finish. Check the backup and installation folders.'))
            result = json.loads(self.report.read_text('utf-8'))
            failed = result['failed']
            if self.mode == 'export':
                if failed:
                    self.status.setText(tr('Export failed; the existing backup was retained.'))
                else:
                    self.status.setText(tr('Exported {value0} plugins').format(value0=result['exported']) + (tr('and settings') if result['settings_included'] else '') + f'。\n{self.filename}')
            else:
                from calibre.customize.ui import config
                config.refresh()
                if result.get('settings_restored'):
                    gprefs.refresh()
                    prefs.refresh()
                self.gui.must_restart_before_config = True
                self.restart_button.show()
                self.status.setText(tr('Imported {value0} plugins; {value1} failed. Restart calibre.').format(value0=len(result['installed']), value1=len(failed))
                    + (tr('\nSettings restored.') if result.get('settings_restored') else tr('\nSettings not restored.')))
            if failed:
                self.details.setPlainText('\n'.join(f"{item['name']}：{item['error']}" for item in failed))
                self.details.show()
        except Exception as error:
            self.status.setText(tr('The operation failed. If import started, restart calibre and check installed plugins.'))
            self.details.setPlainText(str(error))
            self.details.show()
        finally:
            self.process.deleteLater()
            self.process = None
            self.temporary.cleanup()
            self.temporary = None
            self.set_busy(False)

    def reject(self):
        if self.process is None:
            super().reject()

    def closeEvent(self, event):
        if self.process is not None:
            event.ignore()
        else:
            super().closeEvent(event)


class PluginBackupAction(InterfaceAction):
    name = 'Plugin Backup'
    dont_add_to = frozenset(('toolbar', 'toolbar-device', 'toolbar-child', 'menubar', 'menubar-device',
                             'context-menu', 'context-menu-device', 'context-menu-cover-browser',
                             'context-menu-split', 'searchbar'))
    action_spec = (tr('Plugin backup'), 'save.png', tr('Export or import third-party plugins in bulk, optionally including settings'), None)

    def genesis(self):
        self.qaction.setVisible(False)
        self.qaction.triggered.connect(self.open_backup)
        self.preferences_entry = PreferencesEntry(self)
        QApplication.instance().installEventFilter(self.preferences_entry)

    def open_backup(self):
        BackupDialog(self.gui).exec()


class PreferencesEntry(QObject):
    def __init__(self, action):
        super().__init__(action.gui)
        self.action = action

    def eventFilter(self, watched, event):
        if event.type() not in (QEvent.Type.Show, QEvent.Type.Hide):
            return False
        from calibre.gui2.preferences.plugins import ConfigWidget
        if isinstance(watched, ConfigWidget) and event.type() in (QEvent.Type.Show, QEvent.Type.Hide):
            window = watched.window()
            if hasattr(window, 'bb') and isinstance(window.bb, QDialogButtonBox):
                button = getattr(window, '_plugin_backup_button', None)
                if button is None and event.type() == QEvent.Type.Show:
                    button = QPushButton(tr('Export / import plugins…'), window)
                    button.setAutoDefault(False)
                    window.bb.addButton(button, QDialogButtonBox.ButtonRole.ActionRole)
                    button.clicked.connect(lambda: BackupDialog(self.action.gui).exec())
                    window._plugin_backup_button = button
                if button is not None:
                    button.setVisible(event.type() == QEvent.Type.Show)
        return False
