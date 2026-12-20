from calibre_plugins.github_plugin_updater.i18n import _ as tr
import json
import tempfile
from pathlib import Path

from calibre.gui2 import error_dialog, info_dialog, open_local_file, open_url
from calibre.utils.config import JSONConfig, config_dir
from calibre.utils.ipc.launch import Worker
from qt.core import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QProcess,
                     QPushButton, QTableWidget, QTableWidgetItem, Qt, QUrl, QVBoxLayout, QMessageBox)

from .core import DEFAULT_REPO, backup_directory, digest, installed_plugins, repository, source_url, validate_token


class SortItem(QTableWidgetItem):
    def __init__(self, text, key):
        super().__init__(text)
        self.sort_key = key

    def __lt__(self, other):
        return self.sort_key < other.sort_key


class UpdaterDialog(QDialog):
    def __init__(self, gui):
        super().__init__(gui)
        self.gui = gui
        self.setWindowTitle(tr('GitHub Plugin Updater 0.3.7'))
        self.resize(1000, 650)
        self.prefs = JSONConfig('plugins/github_plugin_updater')
        self.rows, self.process, self.temporary = [], None, None
        self.pending_entries = []
        self.sort_column, self.sort_order = None, Qt.SortOrder.AscendingOrder
        self.restart_required = bool(getattr(gui, '_github_plugin_updater_updated', False))
        layout = QVBoxLayout(self)
        note = QLabel(tr('JSON sources compare identity content SHA first; release sources compare the recorded asset SHA, falling back to versions when no baseline or digest exists. Downloads require selection and confirmation; backups are optional.'), self)
        note.setWordWrap(True)
        layout.addWidget(note)
        self.table = QTableWidget(0, 6, self)
        self.table.setHorizontalHeaderLabels([tr('Select all'), tr('Plugin'), tr('Installed version'), tr('Source version'), tr('Update source'), tr('Status')])
        self.table.horizontalHeader().setSectionsClickable(True)
        self.table.horizontalHeader().sectionClicked.connect(self.header_clicked)
        self.table.horizontalHeaderItem(0).setToolTip(tr('Click to select all; click again to deselect all'))
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.cellDoubleClicked.connect(self.open_source)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        row = QHBoxLayout()
        self.sources_button = QPushButton(tr('Manage sources'), self)
        self.sources_button.clicked.connect(self.edit_sources)
        self.check_button = QPushButton(tr('Check for updates'), self)
        self.check_button.clicked.connect(self.check)
        self.bind_button = QPushButton(tr('Bind selected sources'), self)
        self.bind_button.clicked.connect(self.bind)
        self.install_button = QPushButton(tr('Update selected'), self)
        self.install_button.clicked.connect(self.install_selected)
        self.backups_button = QPushButton(tr('Open backup folder'), self)
        self.backups_button.clicked.connect(self.open_backups)
        for button in (self.check_button, self.bind_button, self.install_button, self.backups_button):
            row.addWidget(button)
        layout.addLayout(row)
        self.status = QLabel(tr('Manage sources or check for updates first. Select a source for older packages that are not yet bound.'), self)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.details = QPlainTextEdit(self)
        self.details.setReadOnly(True)
        self.details.setMaximumHeight(140)
        layout.addWidget(self.details)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        self.restart_button = QPushButton(tr('Restart calibre'), self)
        self.restart_button.setEnabled(self.restart_required)
        self.restart_button.clicked.connect(self.restart)
        buttons.addButton(self.restart_button, QDialogButtonBox.ButtonRole.ActionRole)
        buttons.rejected.connect(self.reject)
        self.close_button = buttons.button(QDialogButtonBox.StandardButton.Close)
        footer = QHBoxLayout()
        footer.addWidget(self.sources_button)
        self.backup_settings_button = QPushButton(tr('Set backup folder'), self)
        self.backup_settings_button.setToolTip(str(backup_directory(self.prefs, config_dir)))
        self.backup_settings_button.clicked.connect(self.choose_backup_directory)
        footer.addWidget(self.backup_settings_button)
        self.auto_backup = QCheckBox(tr('Automatic backups'), self)
        self.auto_backup.setChecked(self.prefs.get('auto_backup', True) is not False)
        self.auto_backup.setToolTip(tr('Keep the old ZIP, registry and private settings, which may contain credentials. When off, installation uses temporary recovery files only.'))
        self.auto_backup.toggled.connect(lambda checked: self.prefs.__setitem__('auto_backup', checked))
        footer.addWidget(self.auto_backup)
        footer.addStretch()
        footer.addWidget(buttons)
        layout.addLayout(footer)

    def restart(self):
        if self.restart_required and self.restart_button.isEnabled() and self.process is None and self.gui is not None:
            self.gui.quit(restart=True)

    def edit_sources(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(tr('Manage GitHub / Gitea sources'))
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(tr('Paste one HTTPS GitHub or Gitea repository URL per line. Gitea requires plugins.json and ZIP assets in a stable release. Adding a source trusts its code. Set a separate Gitea token for private repositories.'), dialog))
        text = QPlainTextEdit(dialog)
        text.setPlainText('\n'.join(source_url(source)
                                   for source in self.prefs.get('sources', [DEFAULT_REPO])))
        layout.addWidget(text)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        footer = QHBoxLayout()
        token_button = QPushButton(tr('Set GitHub token'), dialog)
        token_button.clicked.connect(self.edit_token)
        footer.addWidget(token_button)
        gitea_button = QPushButton(tr('Set Gitea token'), dialog)
        gitea_button.clicked.connect(lambda: self.edit_gitea_token(text.toPlainText()))
        footer.addWidget(gitea_button)
        footer.addStretch()
        footer.addWidget(buttons)
        layout.addLayout(footer)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                sources = list(dict((repository(line).lower(), repository(line)) for line in text.toPlainText().splitlines() if line.strip()).values())
                if len(sources) > 30:
                    raise ValueError(tr('A maximum of 30 sources is allowed.'))
                self.prefs['sources'] = [source_url(source) for source in sources]
                self.rows = []
                self.show_rows()
            except Exception as error:
                error_dialog(self, tr('Invalid source'), str(error), show=True)

    def edit_gitea_token(self, sources):
        from . import gitea
        try:
            hosts = sorted({gitea.origin(line) for line in sources.splitlines()
                            if line.strip() and repository(line).startswith('https://')})
        except ValueError as error:
            return error_dialog(self, tr('Invalid source'), str(error), show=True)
        if not hosts:
            return info_dialog(self, tr('Gitea token'), tr('Add a Gitea source URL first.'), show=True)
        dialog = QDialog(self)
        dialog.setWindowTitle(tr('Set Gitea token'))
        layout = QVBoxLayout(dialog)
        note = QLabel(tr('Use a read-only Gitea token. It is stored in plain text in local calibre settings and may be included in backups. It is sent only to the selected HTTPS host, never GitHub or redirects. Saving an empty value clears it.'), dialog)
        note.setWordWrap(True)
        layout.addWidget(note)
        host = QComboBox(dialog)
        host.addItems(hosts)
        layout.addWidget(host)
        token = QLineEdit(dialog)
        token.setEchoMode(QLineEdit.EchoMode.Password)
        saved = dict(self.prefs.get('gitea_tokens', {}))
        token.setText(saved.get(host.currentText(), ''))
        host.currentTextChanged.connect(lambda value: token.setText(saved.get(value, '')))
        layout.addWidget(token)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                value = validate_token(token.text())
                if value:
                    saved[host.currentText()] = value
                else:
                    saved.pop(host.currentText(), None)
                self.prefs['gitea_tokens'] = saved
                self.status.setText(tr('Gitea token settings saved.'))
            except ValueError as error:
                error_dialog(self, tr('Invalid token'), str(error), show=True)

    def edit_token(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(tr('Set GitHub token'))
        dialog.resize(600, 180)
        layout = QVBoxLayout(dialog)
        note = QLabel(tr('Optional fine-grained PAT with read-only access to public repositories. Saving an empty value clears it.\nThe token is stored in plain text in local calibre settings and may be included in exported backups. It is sent only to api.github.com.'), dialog)
        note.setWordWrap(True)
        layout.addWidget(note)
        token = QLineEdit(dialog)
        token.setEchoMode(QLineEdit.EchoMode.Password)
        token.setPlaceholderText(tr('Paste a GitHub Personal Access Token; leave empty to clear'))
        token.setText(self.prefs.get('github_token', ''))
        layout.addWidget(token)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                self.prefs['github_token'] = validate_token(token.text())
                self.status.setText(tr('GitHub token saved.') if self.prefs['github_token'] else tr('GitHub token cleared; using anonymous requests.'))
            except ValueError as error:
                error_dialog(self, tr('Invalid token'), str(error), show=True)

    def selected(self):
        return [self.rows[self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)]
                for row in range(self.table.rowCount())
                if self.table.item(row, 0).checkState() == Qt.CheckState.Checked]

    def open_source(self, row, column):
        if column != 4:
            return
        entry = self.rows[self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)]
        open_url(QUrl(source_url(entry['repo'])))

    def header_clicked(self, column):
        if column == 0:
            self.toggle_all(column)
            return
        self.sort_order = (Qt.SortOrder.DescendingOrder
                           if self.sort_column == column and self.sort_order == Qt.SortOrder.AscendingOrder
                           else Qt.SortOrder.AscendingOrder)
        self.sort_column = column
        self.table.horizontalHeader().setSortIndicatorShown(True)
        self.table.horizontalHeader().setSortIndicator(column, self.sort_order)
        self.table.sortItems(column, self.sort_order)

    def toggle_all(self, column):
        if column != 0 or self.process is not None:
            return
        items = [self.table.item(row, 0) for row in range(self.table.rowCount())]
        items = [item for item in items if item.flags() & Qt.ItemFlag.ItemIsEnabled]
        state = (Qt.CheckState.Unchecked if all(item.checkState() == Qt.CheckState.Checked for item in items)
                 else Qt.CheckState.Checked)
        for item in items:
            item.setCheckState(state)

    def show_rows(self):
        self.table.setRowCount(len(self.rows))
        for row, entry in enumerate(self.rows):
            item = QTableWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, row)
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            if not entry.get('installed', entry['current'] is not None) or entry.get('error'):
                item.setFlags(Qt.ItemFlag.NoItemFlags)
            item.setCheckState(Qt.CheckState.Unchecked)
            self.table.setItem(row, 0, item)
            current = '.'.join(map(str, entry['current'])) if entry['current'] else (
                tr('Failed to load') if entry.get('installed', entry['current'] is not None) else tr('Not installed'))
            for col, value in enumerate((entry['name'], current, '.'.join(map(str, entry['version'])), entry['repo'], entry['status']), 1):
                numeric = entry['current'] if col == 2 else entry['version'] if col == 3 else None
                key = ((0, tuple(numeric)) if numeric else (1, ())) if col in (2, 3) else (0, value.casefold())
                cell = SortItem(value, key)
                if col == 4:
                    cell.setToolTip(tr('Double-click to open the repository'))
                self.table.setItem(row, col, cell)
        if self.sort_column is not None:
            self.table.sortItems(self.sort_column, self.sort_order)
        self.table.resizeColumnsToContents()

    def bind(self):
        entries = self.selected()
        if not entries:
            return
        if len({e['name'] for e in entries}) != len(entries):
            error_dialog(self, tr('Duplicate source'), tr('Only one source can be bound to a plugin at a time.'), show=True)
            return
        text = '\n'.join(f"{e['name']} → {e['repo']}" for e in entries)
        if QMessageBox.question(self, tr('Confirm source binding'), text + tr('\nThis replaces the current binding. The official updater may still update plugins with the same name. Continue?')) != QMessageBox.StandardButton.Yes:
            return
        current = installed_plugins()
        bindings = dict(self.prefs.get('bindings', {}))
        for entry in entries:
            local = current.get(entry['name'])
            if local and local['sha256'] == entry['observed_sha256']:
                bindings[entry['name']] = {'source': entry['source'], 'id': entry['id'], 'accepted_sha256': local['sha256']}
                if entry.get('mode') in ('prefixed', 'single'):
                    local_digest = digest(local['path'])
                    bindings[entry['name']]['package_sha256'] = local_digest
                    if local_digest == entry.get('package_sha256'):
                        bindings[entry['name']]['asset_id'] = entry.get('asset_id')
        self.prefs['bindings'] = bindings
        self.check()

    def check(self):
        if self.restart_required:
            info_dialog(self, tr('Restart required'), tr('Plugins were installed during this session. Restart calibre before checking again.'), show=True)
            return
        self.start({'mode': 'check', 'sources': self.prefs.get('sources', [DEFAULT_REPO])})

    def install_selected(self):
        entries = self.selected()
        if not entries:
            return
        if len({e['name'] for e in entries}) != len(entries):
            error_dialog(self, tr('Duplicate source'), tr('Select only one source for each plugin.'), show=True)
            return
        text = '\n'.join(f"{e['name']}：{e['status']}（{e['repo']}）" for e in entries)
        if any(e.get('rename_to') for e in entries):
            text = tr('Upgrade the renamed plugins below and migrate settings and tracking? Backups may include account data. Conflicting files stop the upgrade.') + '\n\n' + text
        if any(e.get('mode') in ('prefixed', 'single') and not e.get('package_sha256') for e in entries):
            text += tr('\nSome sources provide no asset SHA; their published file digest cannot be verified. ZIP structure, name, version and compatibility will still be checked.')
        auto_backup = self.auto_backup.isChecked()
        text += tr('\nAutomatic backups: ') + (tr('Enabled; packages, registry and private settings are kept. Protect backups containing credentials.') if auto_backup else tr('Disabled; the previous version cannot be restored from here after completion.'))
        if QMessageBox.question(self, tr('Confirm forced installation of selected plugins'), text + tr('\nDownload and overwrite from selected sources, including reinstalls or downgrades, and bind to these sources. Integrity and compatibility checks still apply. Restart afterward. Continue?')) == QMessageBox.StandardButton.Yes:
            self.start({'mode': 'install', 'entries': entries, 'force': True, 'auto_backup': auto_backup})

    def open_backups(self):
        path = backup_directory(self.prefs, config_dir)
        path.mkdir(parents=True, exist_ok=True)
        open_local_file(str(path))

    def choose_backup_directory(self):
        directory = QFileDialog.getExistingDirectory(self, tr('Choose pre-update backup folder'),
                                                     str(backup_directory(self.prefs, config_dir)))
        if not directory:
            return
        try:
            path = Path(directory).resolve()
            path.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryFile(dir=path):
                pass
            self.prefs['backup_dir'] = str(path)
            self.backup_settings_button.setToolTip(str(path))
            self.status.setText(tr('Pre-update backup folder: ') + str(path))
        except Exception as error:
            error_dialog(self, tr('Cannot use backup folder'), str(error), show=True)

    def refresh_installed_rows(self, installed, states=None):
        keys = {(e['source'], e['id']) for e in self.pending_entries if e.get('rename_to', e['name']) in installed}
        for row in range(self.table.rowCount()):
            checkbox = self.table.item(row, 0)
            entry = self.rows[checkbox.data(Qt.ItemDataRole.UserRole)]
            if (entry['source'], entry['id']) not in keys:
                continue
            if entry.get('rename_to'):
                entry['name'] = entry.pop('rename_to')
                self.table.item(row, 1).setText(entry['name'])
            sha = (states or {}).get(entry['name'], {}).get('sha256', entry['sha256'])
            entry.update(current=list(entry['version']), observed_sha256=sha, eligible=False,
                         status=tr('Updated (restart required)'))
            checkbox.setCheckState(Qt.CheckState.Unchecked)
            checkbox.setFlags(Qt.ItemFlag.NoItemFlags)
            self.table.setItem(row, 2, SortItem('.'.join(map(str, entry['current'])), (0, tuple(entry['current']))))
            self.table.setItem(row, 5, SortItem(entry['status'], (0, entry['status'].casefold())))
        if self.sort_column is not None:
            self.table.sortItems(self.sort_column, self.sort_order)

    def start(self, job):
        if self.process is not None:
            return
        self.mode = job['mode']
        self.pending_entries = job.get('entries', [])
        self.temporary = tempfile.TemporaryDirectory(prefix='github-plugin-updater-')
        root = Path(self.temporary.name)
        (root / 'job.json').write_text(json.dumps(job, ensure_ascii=False), encoding='utf-8')
        self.report = root / 'result.json'
        self.status.setText(tr('Checking manifest…') if self.mode == 'check' else (tr('Downloading, backing up and installing…') if job.get('auto_backup', True) else tr('Downloading and installing (without backups)…')))
        self.details.clear()
        for button in (self.sources_button, self.backup_settings_button, self.auto_backup, self.check_button, self.bind_button, self.install_button, self.close_button):
            button.setEnabled(False)
        self.restart_button.setEnabled(False)
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(lambda: self.process.readAllStandardOutput())
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.process_error)
        worker = Worker()
        worker.exe_name = 'calibre-debug'
        command = worker.executable
        command = [command] if isinstance(command, str) else list(command)
        self.process.start(command[0], command[1:] + ['-c',
            'import calibre.customize.ui; from calibre_plugins.github_plugin_updater.core import worker; worker()',
            str(root / 'job.json'), str(self.report)])

    def process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.finished(-1, None)

    def finished(self, code, status):
        try:
            if code != 0 or not self.report.is_file():
                raise ValueError(tr('Background job did not finish. If installation started, check backups and restart calibre.'))
            result = json.loads(self.report.read_text(encoding='utf-8'))
            if result.get('error'):
                raise ValueError(result['error'])
            self.prefs.refresh()
            if self.mode == 'check':
                self.rows = result['rows']
                self.show_rows()
                self.status.setText(tr('Check complete: {value0} updates available.').format(value0=sum((e['eligible'] for e in self.rows))) if not result['errors'] else tr('Some or all sources failed ({value0}); see the reasons below. This does not mean no updates are available.').format(value0=len(result['errors'])))
                self.details.setPlainText('\n'.join(result['errors']))
            else:
                self.restart_required = self.restart_required or bool(result['installed'])
                if self.restart_required and self.gui is not None:
                    self.gui._github_plugin_updater_updated = True
                    self.gui.must_restart_before_config = True
                self.restart_button.setEnabled(self.restart_required)
                self.refresh_installed_rows(result['installed'], result.get('installed_state'))
                self.status.setText(tr('Installed {value0} plugins; {value1} failed. Restart calibre.').format(value0=len(result['installed']), value1=len(result['failed'])))
                self.details.setPlainText('\n'.join(result['failed'] + [tr('Backup: ') + p for p in result['backups']]))
        except Exception as error:
            self.status.setText(str(error))
            if self.mode == 'install':
                self.restart_required = True
                self.restart_button.setEnabled(False)
        finally:
            self.process.deleteLater()
            self.process = None
            self.temporary.cleanup()
            self.temporary = None
            for button in (self.sources_button, self.backup_settings_button, self.auto_backup, self.check_button, self.bind_button, self.install_button, self.close_button):
                button.setEnabled(True)

    def reject(self):
        if self.process is None:
            super().reject()

    def closeEvent(self, event):
        if self.process is not None:
            event.ignore()
        else:
            super().closeEvent(event)
