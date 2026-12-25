from calibre_plugins.plugin_hub.i18n import _ as tr
import json
import tempfile
from pathlib import Path

from calibre.customize import InterfaceActionBase, PluginInstallationType
from calibre.customize.ui import find_plugin
from calibre.gui2 import error_dialog, info_dialog, open_local_file, open_url
from calibre.utils.config import JSONConfig, config_dir
from calibre.utils.ipc.launch import Worker
from qt.core import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QProcess,
                     QHeaderView, QPushButton, QSplitter, QTableWidget, QTableWidgetItem, Qt, QUrl, QVBoxLayout, QMessageBox)

from .core import DEFAULT_REPO, backup_directory, evaluate_catalog, inventory, installed_plugins, repository, source_url, validate_token


def hub_preferences():
    prefs = JSONConfig('plugins/plugin_hub')
    # The independent file, even if intentionally empty, ends the one-time import.
    if not (Path(config_dir) / 'plugins' / 'plugin_hub.json').exists():
        prefs.update(JSONConfig('plugins/github_plugin_updater'))
        prefs.commit()
    return prefs


class SortItem(QTableWidgetItem):
    def __init__(self, text, key):
        super().__init__(text)
        self.sort_key = key

    def __lt__(self, other):
        return self.sort_key < other.sort_key


class PluginTable(QTableWidget):
    # The first release of a double-click may already have toggled the native checkbox.
    first_click = None
    skip_release = False

    def mousePressEvent(self, event):
        self.skip_release = False
        item = self.itemAt(event.position().toPoint())
        self.first_click = (item, item.checkState()) if item and item.column() == 0 else None
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        item = self.itemAt(event.position().toPoint())
        if event.button() == Qt.MouseButton.LeftButton and item:
            if item.column() == 1 and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                QApplication.clipboard().setText(item.text())
                return
            if item.column() == 0:
                self.skip_release = True
                if not self.first_click or self.first_click != (item, item.checkState()):
                    return
        super().mouseDoubleClickEvent(event)

    def mouseReleaseEvent(self, event):
        if self.skip_release and event.button() == Qt.MouseButton.LeftButton:
            self.skip_release = False
            return
        super().mouseReleaseEvent(event)


class UpdaterDialog(QDialog):
    DEFAULT_WIDTHS = (48, 215, 90, 95, 190, 170, 110, 165)

    def __init__(self, gui):
        super().__init__(gui)
        self.gui = gui
        self.setWindowTitle(tr('Plugin Hub 0.4.10'))
        available = self.screen().availableGeometry()
        self.prefs = hub_preferences()
        layout_state = self.prefs.get('main_layout', {})
        if not isinstance(layout_state, dict):
            layout_state = {}
        size = layout_state.get('size')
        if not self.valid_dimensions(size, 2):
            size = (1200, 650)
        max_width = max(1, available.width() - 32)
        self.setMinimumWidth(min(1200, max_width))
        self.resize(min(size[0], max_width), min(size[1], max(1, available.height() - 64)))
        self.rows, self.process, self.temporary = [], None, None
        self.pending_entries = []
        self.skipped = ''
        self.sort_column, self.sort_order = None, Qt.SortOrder.AscendingOrder
        self.session_local = getattr(gui, '_plugin_hub_local', None)
        self.pending_restart = getattr(gui, '_plugin_hub_pending_restart', set())
        self.restart_required = bool(getattr(gui, '_plugin_hub_updated', False))
        layout = QVBoxLayout(self)
        self.catalog = []
        self.complete = False
        bar = QHBoxLayout()
        self.official = QCheckBox(tr('Use calibre directory'), self)
        self.official.setChecked(self.prefs.get('official_enabled', True))
        self.official.toggled.connect(self.toggle_official)
        bar.addWidget(self.official)
        bar.addStretch()
        self.discover = QPushButton(tr('Browse other sources'), self)
        self.search = QPushButton(tr('Search calibre plugins'), self)
        self.discover.clicked.connect(lambda: self.browse(False))
        self.search.clicked.connect(lambda: self.browse(True))
        bar.addWidget(self.discover)
        bar.addWidget(self.search)
        layout.addLayout(bar)
        note = QLabel(tr('✓ Official   ○ Other source   △ Unknown origin   ✕ Not listed   ? Unavailable   ! Local SHA-256 changed'), self)
        note.setWordWrap(True)
        layout.addWidget(note)
        self.table = PluginTable(0, 8, self)
        self.table.setHorizontalHeaderLabels([tr('Select all'), tr('Plugin'), tr('Installed version'), tr('Source version'),
                                              tr('Status'), tr('Update source'), tr('Official'), tr('Installation record')])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.horizontalHeader().setSectionsClickable(True)
        self.table.horizontalHeader().sectionClicked.connect(self.header_clicked)
        self.table.horizontalHeaderItem(0).setToolTip(tr('Click to select all; click again to deselect all'))
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.cellDoubleClicked.connect(self.double_clicked)
        widths = layout_state.get('widths')
        if not self.valid_dimensions(widths, self.table.columnCount()):
            widths = self.DEFAULT_WIDTHS
        elif layout_state.get('status_column') != 4:
            widths = list(widths)
            widths[4], widths[5] = widths[5], widths[4]
        for col, width in enumerate(widths):
            self.table.setColumnWidth(col, width)
        layout.addWidget(self.table)
        row = QHBoxLayout()
        self.sources_button = QPushButton(tr('Manage sources'), self)
        self.sources_button.clicked.connect(self.edit_sources)
        self.check_button = QPushButton(tr('Check for updates'), self)
        self.check_button.clicked.connect(self.check)
        self.bind_button = QPushButton(tr('View / switch source'), self)
        self.bind_button.clicked.connect(self.bind)
        self.install_button = QPushButton(tr('Update selected'), self)
        self.install_button.clicked.connect(self.install_selected)
        self.remove_button = QPushButton(tr('Remove plugins'), self)
        self.remove_button.setAutoDefault(False)
        self.remove_button.clicked.connect(self.remove_selected)
        self.table.itemChanged.connect(self.update_action)
        self.backups_button = QPushButton(tr('Open backup folder'), self)
        self.backups_button.clicked.connect(self.open_backups)
        for button in (self.check_button, self.bind_button, self.install_button, self.remove_button, self.backups_button):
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
        self.files_button = QPushButton(tr('Install from files'), self)
        self.files_button.clicked.connect(self.install_files)
        footer.addWidget(self.files_button)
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
        self.reset_inventory()

    @staticmethod
    def valid_dimensions(values, count):
        return (isinstance(values, list) and len(values) == count
                and all(type(n) is int and 0 < n <= 65535 for n in values))

    def save_layout(self):
        size = self.normalGeometry().size() if self.isMaximized() else self.size()
        self.prefs.refresh()
        self.prefs['main_layout'] = {
            'size': [size.width(), size.height()],
            'status_column': 4,
            'widths': [self.table.columnWidth(i) for i in range(self.table.columnCount())],
        }

    def done(self, result):
        self.save_layout()
        super().done(result)

    def reset_inventory(self):
        self.catalog = []
        self.complete = False
        self.rows = inventory(self.session_local if self.session_local is not None else installed_plugins(self.prefs.get('bindings', {})), self.prefs.get('bindings', {}), [], False)
        self.show_rows()

    def toggle_official(self, enabled):
        self.prefs['official_enabled'] = enabled
        self.reset_inventory()

    def restart(self):
        if self.restart_required and self.restart_button.isEnabled() and self.process is None and self.gui is not None:
            self.save_layout()
            self.gui.quit(restart=True)

    def edit_sources(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(tr('Manage GitHub / Gitea sources'))
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(tr('Paste one HTTPS GitHub or Gitea repository URL per line. A single ZIP can be inspected without plugins.json. Adding a source trusts its code. Set a separate Gitea token for private repositories.'), dialog))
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
                self.reset_inventory()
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

    def double_clicked(self, row, column):
        item = self.table.item(row, 0)
        if column not in (1, 5):
            if self.process is None and item.flags() & Qt.ItemFlag.ItemIsUserCheckable:
                item.setCheckState(Qt.CheckState.Unchecked if item.checkState() == Qt.CheckState.Checked
                                   else Qt.CheckState.Checked)
            return
        entry = self.rows[item.data(Qt.ItemDataRole.UserRole)]
        if column == 5:
            self.visit_source(entry)
        elif self.process is None:
            self.open_options(entry)

    def open_options(self, entry):
        name = entry['name']
        title = tr('Plugin options')
        if not entry.get('installed', entry['current'] is not None):
            return info_dialog(self, title, tr('Not installed'), show=True)
        try:
            plugin = find_plugin(name)
            if (name in self.pending_restart or plugin is None or plugin.installation_type != PluginInstallationType.EXTERNAL
                    or list(plugin.version) != entry['current']):
                return info_dialog(self, title, tr('Restart calibre before opening options for this plugin.'), show=True)
            if not plugin.is_customizable():
                return info_dialog(self, title, tr('This plugin has no configurable options.'), show=True)
            if isinstance(plugin, InterfaceActionBase) and not getattr(plugin, 'actual_iaction_plugin_loaded', False):
                return info_dialog(self, title, tr('Restart calibre before opening options for this plugin.'), show=True)
            plugin.do_user_config(self.gui)
        except Exception as error:
            error_dialog(self, title, tr('Could not open plugin options.'), det_msg=str(error), show=True)

    @staticmethod
    def visit_source(entry):
        if entry.get('source') == 'calibre:official':
            if entry.get('thread_url', '').startswith('https://'):
                open_url(QUrl(entry['thread_url']))
        elif entry.get('repo') and (entry.get('mode') or entry.get('url')):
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

    def update_action(self, item=None):
        if item is not None and item.column() != 0:
            return
        selected = self.selected()
        self.install_button.setEnabled(bool(selected) and self.process is None)
        self.remove_button.setEnabled(self.install_button.isEnabled() and any(e['name'] != 'Plugin Hub' for e in selected))
        self.install_button.setText(tr('Update / reinstall selected') if any(
            e.get('reinstallable') for e in selected) else tr('Update selected'))

    def toggle_all(self, column):
        if column != 0 or self.process is not None:
            return
        items = [self.table.item(row, 0) for row in range(self.table.rowCount())]
        items = [item for item in items if item.flags() & Qt.ItemFlag.ItemIsEnabled]
        if not items:
            return
        state = (Qt.CheckState.Unchecked if all(item.checkState() == Qt.CheckState.Checked for item in items)
                 else Qt.CheckState.Checked)
        self.table.blockSignals(True)
        for item in items:
            item.setCheckState(state)
        self.table.blockSignals(False)
        self.update_action()

    def show_rows(self):
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.rows))
        for row, entry in enumerate(self.rows):
            item = QTableWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, row)
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            if entry.get('installed', entry['current'] is not None):
                item.setCheckState(Qt.CheckState.Unchecked)
                item.setToolTip(tr('Reinstall the same version from the tracked source')
                                if entry.get('reinstallable') else entry['status'])
            else:
                item.setFlags(Qt.ItemFlag.NoItemFlags)
                item.setToolTip(entry['status'])
            self.table.setItem(row, 0, item)
            current = '.'.join(map(str, entry['current'])) if entry['current'] else (
                tr('Failed to load') if entry.get('installed', entry['current'] is not None) else tr('Not installed'))
            origin_label = tr('Local file') if entry.get('origin') == 'local:file' else entry.get('origin') or tr('Unknown')
            if entry.get('project_match'):
                origin_label = tr('This repository (hash match)')
            status = entry['status']
            if (entry['current'] and entry['current'] == entry['version']
                    and status.removesuffix(tr('; source provides no asset SHA')) in
                    (tr('Identical content'), tr('Identical asset'))):
                status = tr('Up to date')
            for col, value in enumerate((entry['name'], current, '.'.join(map(str, entry['version'])), status,
                                        entry['repo'] or '—', entry.get('symbol', '') + ' ' +
                                        '.'.join(map(str, entry.get('official_version', []))), origin_label), 1):
                numeric = entry['current'] if col == 2 else entry['version'] if col == 3 else None
                key = ((0, tuple(numeric)) if numeric else (1, ())) if col in (2, 3) else (0, value.casefold())
                cell = SortItem(value, key)
                cell.setToolTip(entry['status'] if col == 4 else value)
                if col == 1:
                    cell.setToolTip(value + '\n' + tr('Double-click to open plugin options. Ctrl+double-click to copy the name.'))
                if col == 4 and entry.get('mode') == 'calibre-official':
                    cell.setToolTip(value + '\n' + tr('The official index fingerprint tracks release information. The ZIP checksum tracks local changes.'))
                if col == 5:
                    cell.setToolTip(value + '\n' + tr('Installation record') + ' · ' + origin_label +
                                    '\n' + tr('Double-click to open the source page'))
                self.table.setItem(row, col, cell)
        if self.sort_column is not None:
            self.table.sortItems(self.sort_column, self.sort_order)
        self.table.blockSignals(False)
        self.update_action()

    def bind(self):
        index = self.table.currentRow()
        if index < 0:
            self.status.setText(tr('Select a plugin row first'))
            return
        row = self.rows[self.table.item(index, 0).data(Qt.ItemDataRole.UserRole)]
        if row.get('warning') and row.get('local_package'):
            answer = QMessageBox.question(self, tr('Local SHA-256 changed'),
                tr('Accept this ZIP as the local baseline without changing the installation record? Choose No to see other sources.'),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel)
            if answer == QMessageBox.StandardButton.Cancel:
                return
            if answer == QMessageBox.StandardButton.Yes:
                bindings = dict(self.prefs.get('bindings', {}))
                name = row['name']
                if installed_plugins().get(name, {}).get('package_sha256') == row['local_package']:
                    bindings[name] = dict(bindings[name], local_baseline=row['local_package'])
                    self.prefs['bindings'] = bindings
                self.check()
                return
        self.browse(None, row['name'])

    def browse(self, official, name=None):
        if self.process is not None:
            return
        if official and not self.official.isChecked():
            self.status.setText(tr('Enable the calibre directory first'))
            return
        if not self.catalog:
            self.after_check = (official, name)
            self.check()
            return
        candidates = [e for e in self.catalog if (e['name'] == name if name else
                      not e['installed'] and not e.get('deprecated') and
                      (e['source'] == 'calibre:official') == official)]
        dialog = QDialog(self)
        dialog.resize(900, 520)
        dialog.setWindowTitle(name or (self.search.text() if official else self.discover.text()))
        layout = QVBoxLayout(dialog)
        query = QLineEdit(dialog)
        query.setPlaceholderText(tr('Search name, author, category, platform or description'))
        layout.addWidget(query)
        table = QTableWidget(0, 5, dialog)
        table.setHorizontalHeaderLabels([tr('Plugin'), tr('Source version'), tr('Update source'),
                                         tr('Author'), tr('Status')])
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setSectionsMovable(True)
        header.setMinimumSectionSize(48)
        table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        table.setWordWrap(False)
        widths = (225, 105, 125, 205, 160) if official else (195, 100, 270, 110, 145)
        for col, width in enumerate(widths):
            table.setColumnWidth(col, width)
        splitter = QSplitter(Qt.Orientation.Vertical, dialog)
        splitter.addWidget(table)
        layout.addWidget(splitter)
        detail = QPlainTextEdit(dialog)
        detail.setReadOnly(True)
        splitter.addWidget(detail)
        splitter.setChildrenCollapsible(False)
        splitter.setSizes([320, 100])
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel, dialog)
        apply = buttons.addButton(tr('Replace and track') if name else tr('Install'),
                                  QDialogButtonBox.ButtonRole.AcceptRole)
        apply.setEnabled(False)
        track = buttons.addButton(tr('Track only'), QDialogButtonBox.ButtonRole.ActionRole)
        track.setVisible(bool(name))
        track.setEnabled(False)
        track.clicked.connect(lambda: dialog.done(2))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        visible = []

        def populate(text):
            table.setRowCount(0)
            detail.clear()
            apply.setEnabled(False)
            track.setEnabled(False)
            visible.clear()
            for e in candidates:
                if text.casefold() not in ' '.join(str(e.get(k, '')) for k in (
                        'name', 'index_name', 'author', 'description', 'category', 'supported_platforms', 'repo')).casefold():
                    continue
                i = len(visible)
                visible.append(e)
                table.insertRow(i)
                for col, value in enumerate((e.get('index_name') or e['name'], '.'.join(map(str, e['version'])),
                                             e['repo'], e.get('author', ''), e['status'])):
                    cell = QTableWidgetItem(value)
                    cell.setToolTip(value)
                    if col == 2:
                        cell.setToolTip(tr('Double-click to open the source page') + '\n' + value)
                    table.setItem(i, col, cell)

        def visit(row, column):
            if column == 0:
                QApplication.clipboard().setText(table.item(row, column).text())
            elif column == 2 and 0 <= row < len(visible):
                self.visit_source(visible[row])

        table.cellDoubleClicked.connect(visit)

        def show_detail():
            i = table.currentRow()
            if not 0 <= i < len(visible):
                return
            e = visible[i]
            apply.setEnabled(not e.get('error'))
            track.setEnabled(not e.get('error'))
            detail.setPlainText(' · '.join(filter(None, [e['name'], e.get('category'), e.get('last_modified'),
                                'calibre ≥ ' + '.'.join(map(str, e.get('minimum_calibre_version') or [])),
                                ', '.join(e.get('supported_platforms') or [])])) + '\n' +
                                e.get('description', '') + '\n' + e.get('thread_url', ''))

        query.textChanged.connect(populate)
        table.itemSelectionChanged.connect(show_detail)
        populate('')
        action = dialog.exec()
        if action not in (QDialog.DialogCode.Accepted, 2) or table.currentRow() < 0:
            return
        entry = dict(visible[table.currentRow()], fresh=not name, replace=bool(name))
        if action == 2 and name:
            bindings = dict(self.prefs.get('bindings', {}))
            previous = bindings.get(name, {})
            if previous != entry['observed_binding']:
                self.check()
                return
            if (previous.get('id'), previous.get('source')) != (entry['id'], entry['source']):
                bindings[name] = dict(previous, id=entry['id'], source=entry['source'], pending_switch=True)
                self.prefs['bindings'] = bindings
            self.check()
            return
        self.confirm_install(entry)

    def check(self):
        self.start({'mode': 'check', 'refresh': not getattr(self, 'after_check', None), 'official': self.official.isChecked(), 'sources': self.prefs.get('sources', [DEFAULT_REPO])})

    def install_files(self):
        if self.process is not None:
            return
        paths, _ = QFileDialog.getOpenFileNames(self, tr('Install from files'), '', 'ZIP (*.zip)')
        if not paths:
            return
        backup = self.auto_backup.isChecked()
        prompt = (tr('These ZIPs will run code. Matching plugins will be backed up and replaced. Continue?')
                  if backup else tr('These ZIPs will run code and replace matching plugins without keeping backups. Continue?'))
        if QMessageBox.question(self, tr('Install from files'), prompt + '\n' + '\n'.join(paths),
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            self.start({'mode': 'files', 'files': paths, 'auto_backup': backup})

    def remove_selected(self):
        entries = [dict(name=e['name'], local_package=e.get('local_package'))
                   for e in self.selected() if e['name'] != 'Plugin Hub']
        if not entries or self.process is not None:
            return
        box = QMessageBox(self)
        box.setWindowTitle(tr('Remove plugins'))
        box.setIcon(QMessageBox.Icon.Warning)
        box.setTextFormat(Qt.TextFormat.PlainText)
        backup = self.auto_backup.isChecked()
        prompt = (tr('Back up and remove {count} checked plugins?') if backup
                  else tr('Remove {count} checked plugins without keeping backups?'))
        box.setText(prompt.format(count=len(entries)))
        names = '\n'.join(e['name'] for e in entries)
        if len(entries) > 10:
            box.setDetailedText(names)
            names = tr('See details for the full list.')
        box.setInformativeText(names + '\n\n' + tr('Tracking records will be cleared. Plugin Hub is excluded.'))
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        if box.exec() == QMessageBox.StandardButton.Yes:
            self.start({'mode': 'remove', 'entries': entries, 'auto_backup': backup})

    def install_selected(self):
        if self.process is not None:
            return
        entries = self.selected()
        if not entries:
            return
        if len({e['name'] for e in entries}) != len(entries):
            error_dialog(self, tr('Duplicate source'), tr('Select only one source for each plugin.'), show=True)
            return
        ready = [dict(e, replace=bool(e.get('manual_replace'))) for e in entries
                 if e.get('eligible') or e.get('manual_replace')]
        skipped = [e for e in entries if not (e.get('eligible') or e.get('manual_replace'))]
        self.details.setPlainText('\n'.join(f"{e['name']}：{e['status']}" for e in skipped))
        if not ready:
            self.status.setText(tr('No actionable selections. See details below.'))
            return
        backup = self.auto_backup.isChecked()
        renames = [e['name'] + ' → ' + e['rename_to'] for e in ready if e.get('rename_to')]
        if renames and QMessageBox.question(self, tr('Update selected'),
                tr('Upgrade the renamed plugins below and migrate settings and tracking? Backups may include account data. Conflicting files stop the upgrade.') + '\n\n' + '\n'.join(renames),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return
        self.start({'mode': 'install', 'entries': ready, 'force': False, 'auto_backup': backup,
                    'skipped': self.details.toPlainText()})

    def confirm_install(self, e):
        entries = [e]
        text = f"{e['name']}：{e['status']}（{e['repo']}）"
        text += '\n' + ('.'.join(map(str, e.get('current') or [])) or '—') + ' → ' + '.'.join(map(str, e['version']))
        if e.get('replace'):
            text += '\n' + tr('Replace the installed ZIP and track this source. Versions may differ across sources.')
        if any(e.get('mode') in ('prefixed', 'single', 'calibre-official') and not e.get('package_sha256') for e in entries):
            text += tr('\nSome sources provide no asset SHA; their published file digest cannot be verified. ZIP structure, name, version and compatibility will still be checked.')
        auto_backup = self.auto_backup.isChecked()
        text += tr('\nAutomatic backups: ') + (tr('Enabled; packages, registry and private settings are kept. Protect backups containing credentials.') if auto_backup else tr('Disabled; the previous version cannot be restored from here after completion.'))
        question = tr('Install and run code from these sources? Restart calibre once when finished.')
        answer = QMessageBox.question(self, tr('Confirm installation'), text + '\n' + question,
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                      QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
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
        keys = {(e['source'], e['id']) for e in self.pending_entries if e['name'] in installed}
        for row in range(self.table.rowCount()):
            checkbox = self.table.item(row, 0)
            entry = self.rows[checkbox.data(Qt.ItemDataRole.UserRole)]
            if (entry['source'], entry['id']) not in keys:
                continue
            sha = (states or {}).get(entry['name'], {}).get('sha256', entry['sha256'])
            entry.update(current=list(entry['version']), observed_sha256=sha, eligible=False,
                         status=tr('Updated (restart required)'))
            checkbox.setCheckState(Qt.CheckState.Unchecked)
            checkbox.setFlags(Qt.ItemFlag.NoItemFlags)
            self.table.setItem(row, 2, SortItem('.'.join(map(str, entry['current'])), (0, tuple(entry['current']))))
            self.table.setItem(row, 4, SortItem(entry['status'], (0, entry['status'].casefold())))
        if self.sort_column is not None:
            self.table.sortItems(self.sort_column, self.sort_order)

    def start(self, job):
        if self.process is not None:
            return
        self.skipped = job.get('skipped', '')
        self.mode = job['mode']
        if self.mode == 'check':
            self.catalog = []
            self.rows = []
            self.show_rows()
        self.pending_entries = job.get('entries', [])
        self.temporary = tempfile.TemporaryDirectory(prefix='plugin-hub-')
        root = Path(self.temporary.name)
        (root / 'job.json').write_text(json.dumps(job, ensure_ascii=False), encoding='utf-8')
        self.report = root / 'result.json'
        self.status.setText(tr('Checking manifest…') if self.mode == 'check' else (tr('Downloading, backing up and installing…') if job.get('auto_backup', True) else tr('Downloading and installing (without backups)…')))
        if self.mode == 'remove':
            self.status.setText(tr('Remove plugins') + '…')
        if self.mode == 'files':
            self.status.setText(tr('Install from files') + '…')
        self.details.clear()
        for button in (self.official, self.discover, self.search, self.files_button, self.sources_button, self.backup_settings_button, self.auto_backup, self.check_button, self.bind_button, self.install_button, self.remove_button, self.close_button):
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
            'import calibre.customize.ui; from calibre_plugins.plugin_hub.core import worker; worker()',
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
                self.catalog = result.get('catalog', [])
                self.complete = result.get('complete', False)
                self.rows = result['rows']
                self.show_rows()
                self.status.setText(tr('Check complete: {value0} updates available.').format(value0=sum((e['eligible'] for e in self.rows))) if not result['errors'] else tr('Some or all sources failed ({value0}); see the reasons below. This does not mean no updates are available.').format(value0=len(result['errors'])))
                self.details.setPlainText('\n'.join(result['errors']))
            else:
                self.restart_required = self.restart_required or bool(result.get('removed') or result.get('installed'))
                self.pending_restart.update(result.get('installed', []))
                if self.restart_required and self.gui is not None:
                    self.gui._plugin_hub_updated = True
                    self.gui._plugin_hub_pending_restart = self.pending_restart
                    self.gui._plugin_hub_local = result.get('local', self.session_local)
                self.restart_button.setEnabled(self.restart_required)
                if 'local' in result:
                    self.session_local = result['local']
                    # Reuse downloaded metadata but refresh every local fingerprint and binding.
                    catalog = [dict(e, error=e.get('source_error')) for e in self.catalog]
                    refreshed = evaluate_catalog(catalog, self.session_local, self.prefs.get('bindings', {}),
                                                 self.complete, [])
                    self.catalog = refreshed['catalog']
                    self.rows = refreshed['rows']
                    self.show_rows()
                elif result.get('installed'):
                    self.refresh_installed_rows(result['installed'], result.get('installed_state'))
                if self.mode == 'remove':
                    self.status.setText(tr('Removed {count} plugins. Continue or restart calibre when finished.').format(count=len(result['removed']))
                                        if result['removed'] else tr('Removal incomplete'))
                else:
                    self.status.setText(tr('Installed {value0} plugins; {value1} failed. Continue or restart calibre when finished.').format(value0=len(result['installed']), value1=len(result['failed'])))
                self.details.setPlainText('\n'.join(result['failed'] + [tr('Backup: ') + p for p in result['backups']]))
                if self.skipped:
                    self.details.appendPlainText(tr('Skipped') + '\n' + self.skipped)
        except Exception as error:
            self.status.setText(str(error))
            if self.mode == 'check':
                self.reset_inventory()
            if self.mode in ('install', 'files', 'remove'):
                self.restart_required = True
                self.restart_button.setEnabled(False)
        finally:
            self.process.deleteLater()
            self.process = None
            self.temporary.cleanup()
            self.temporary = None
            for button in (self.official, self.discover, self.search, self.files_button, self.sources_button, self.backup_settings_button, self.auto_backup, self.check_button, self.bind_button, self.install_button, self.remove_button, self.close_button):
                button.setEnabled(True)

            self.restart_button.setEnabled(self.restart_required)
            self.update_action()
            pending = getattr(self, 'after_check', None)
            self.after_check = None
            if pending and self.catalog:
                self.browse(*pending)

    def reject(self):
        if self.process is None:
            super().reject()

    def closeEvent(self, event):
        if self.process is not None:
            event.ignore()
        else:
            super().closeEvent(event)
