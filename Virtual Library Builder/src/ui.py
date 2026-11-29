from calibre_plugins.virtual_library_builder.i18n import _ as tr
from html import escape

from qt.core import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox, QTabWidget, QWidget,
    QPlainTextEdit, Qt, QIcon, QPixmap, QMenu, QToolButton, QAbstractItemView, QListWidget, QListWidgetItem, QStackedWidget,
)
from calibre.gui2 import error_dialog, info_dialog, question_dialog
from calibre.gui2.actions import InterfaceAction
from calibre_plugins.virtual_library_builder import core
from calibre_plugins.virtual_library_builder.conditions import ConditionsTable


class BuilderAction(InterfaceAction):
    name = 'Virtual Library Builder'
    action_spec = (tr('Library Builder'), None, tr('Create virtual libraries from conditions or field values'), ())
    action_type = 'current'
    popup_type = QToolButton.ToolButtonPopupMode.MenuButtonPopup

    def genesis(self):
        pixmap = QPixmap()
        pixmap.loadFromData(self.load_resources(['images/icon.png'])['images/icon.png'])
        self.qaction.setIcon(QIcon(pixmap))
        self.qaction.triggered.connect(self.show_builder)
        self.menu = QMenu(self.gui)
        self.menu.addAction(self.qaction.icon(), tr('Open Library Builder'), self.show_builder)
        self.filter_action = self.menu.addAction(QIcon.ic('search.png'), tr('Condition Filter'), self.show_filter)
        self.find_action = self.menu.addAction(QIcon.ic('search.png'), tr('Quick Find'), self.show_find)
        self.find_action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        self.gui.addAction(self.find_action)
        self.gui.keyboard.register_shortcut('library_builder_quick_find', tr('Quick Find'),
                                           default_keys=(), action=self.find_action, group=tr('Library Builder'))
        self.qaction.setMenu(self.menu)

    def show_builder(self):
        if self.gui.current_view() is not self.gui.library_view:
            return info_dialog(self.gui, tr('Library Builder'), tr('Switch back to the library first.'), show=True)
        BuilderDialog(self.gui).exec()


    def show_filter(self):
        if self.gui.current_view() is not self.gui.library_view:
            return info_dialog(self.gui, tr('Condition Filter'), tr('Switch back to the library first.'), show=True)
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        dialog = getattr(self, 'search_filter_dialog', None)
        if dialog is not None and dialog.isVisible() and dialog.db is self.gui.current_db:
            dialog.showNormal()
            dialog.raise_()
            dialog.activateWindow()
            return dialog
        if dialog is not None:
            dialog.close()
            dialog.deleteLater()
        self.search_filter_dialog = QueryHelper(gui=self.gui)
        self.search_filter_dialog.show()
        self.search_filter_dialog.raise_()
        self.search_filter_dialog.activateWindow()
        return self.search_filter_dialog

    def show_find(self):
        if self.gui.current_view() is not self.gui.library_view:
            return info_dialog(self.gui, tr('Quick Find'), tr('Switch back to the library first.'), show=True)
        from calibre_plugins.virtual_library_builder.quick_find import QuickFind
        dialog = getattr(self, 'quick_find_dialog', None)
        if dialog is None or dialog.db is not self.gui.current_db:
            if dialog is not None:
                dialog.close()
                dialog.deleteLater()
            self.quick_find_dialog = dialog = QuickFind(self.gui)
        dialog.showNormal()
        dialog.raise_()
        dialog.activateWindow()
        dialog.text.setFocus()
        dialog.text.selectAll()

    def shutting_down(self):
        for name in ('search_filter_dialog', 'quick_find_dialog'):
            dialog = getattr(self, name, None)
            if dialog is not None:
                dialog.close()
        return True


class BuilderDialog(QDialog):
    def __init__(self, gui):
        super().__init__(gui)
        self.gui = gui
        self.db = gui.current_db
        self.metadata = core.fields(self.db)
        self.rows = []
        self.editing = None
        self.loaded_search = None
        self.setWindowTitle(tr('Library Builder 0.1.19'))
        action = getattr(gui, 'iactions', {}).get('Virtual Library Builder')
        if action is not None:
            self.setWindowIcon(action.qaction.icon())
        self.resize(1000, 840)
        layout = QVBoxLayout(self)
        label = QLabel(tr('Preview the entire physical library. New matching books are included automatically; books are not moved.'))
        label.setWordWrap(True)
        layout.addWidget(label)
        self.tabs = QTabWidget()
        content = QHBoxLayout()
        self.libraries = QListWidget()
        self.libraries.setMaximumWidth(210)
        self.libraries.setAccessibleName(tr('Select a virtual library to edit'))
        library_pane = QWidget()
        library_layout = QVBoxLayout(library_pane)
        library_layout.setContentsMargins(0, 0, 0, 0)
        library_layout.addWidget(self.libraries)
        moves = QHBoxLayout()
        self.move_up = QPushButton(tr('Move up'))
        self.move_down = QPushButton(tr('Move down'))
        for button, delta in ((self.move_up, -1), (self.move_down, 1)):
            button.setToolTip(tr('Order is saved immediately and synchronized with native virtual library tabs'))
            button.clicked.connect(lambda unused=False, delta=delta: self.move_library(delta))
            moves.addWidget(button)
        library_layout.addLayout(moves)
        library_layout.addWidget(QLabel(tr('Order saved immediately')))
        self.libraries.currentRowChanged.connect(self.update_move_buttons)
        self.delete = QPushButton(tr('Delete selected virtual library'))
        self.delete.setEnabled(False)
        self.delete.clicked.connect(self.delete_library)
        library_layout.addWidget(self.delete)
        content.addWidget(library_pane)
        content.addWidget(self.tabs, 1)
        layout.addLayout(content, 1)
        single = QWidget()
        sl = QVBoxLayout(single)
        self.name = QLineEdit()
        self.name.setMaxLength(40)
        self.name.setPlaceholderText(tr('Virtual library name (up to 40 characters)'))
        self.name.setAccessibleName(tr('Virtual library name'))
        sl.addWidget(self.name)
        self.advanced = QCheckBox(tr('Edit advanced conditions (search expression)'))
        self.advanced.toggled.connect(self.toggle_advanced)
        sl.addWidget(self.advanced)
        self.editor_stack = QStackedWidget()
        self.editor_stack.setMinimumHeight(340)
        sl.addWidget(self.editor_stack, 1)
        basic_page = QWidget()
        basic_layout = QVBoxLayout(basic_page)
        basic_layout.setContentsMargins(0, 0, 0, 0)
        advanced_page = QWidget()
        advanced_layout = QVBoxLayout(advanced_page)
        advanced_layout.setContentsMargins(0, 0, 0, 0)
        self.editor_stack.addWidget(basic_page)
        self.editor_stack.addWidget(advanced_page)
        self.conditions = ConditionsTable(self.metadata)
        basic_layout.addWidget(QLabel(tr('Each condition is parenthesized. Use Start group and End group for grouping; AND/OR connects conditions or groups.')))
        basic_layout.addWidget(self.conditions, 1)
        self.form_search = QPlainTextEdit()
        self.form_search.setReadOnly(True)
        self.form_search.setMaximumHeight(60)
        self.form_search.setPlaceholderText(tr('Generated search expression'))
        self.conditions.changed.connect(self.update_form_search)
        basic_layout.addWidget(self.form_search)
        add = QPushButton(tr('+ Add condition'))
        add.clicked.connect(self.add_condition)
        basic_layout.addWidget(add)
        self.raw = QPlainTextEdit()
        self.raw.setAccessibleName(tr('Original search expression'))
        self.raw.setPlaceholderText(tr('Original search expression'))
        advanced_layout.addWidget(self.raw, 1)
        self.raw_note = QLabel(tr('Edit a calibre search expression directly. Supports and, or, not and parentheses; syntax is checked before saving.'))
        self.raw_note.setWordWrap(True)
        raw_footer = QHBoxLayout()
        raw_footer.addWidget(self.raw_note, 1)
        self.query_helper = QPushButton(tr('Condition builder...'))
        self.query_helper.clicked.connect(self.open_query_helper)
        raw_footer.addWidget(self.query_helper)
        advanced_layout.addLayout(raw_footer)
        self.add_button = add
        self.tabs.addTab(single, tr('Build conditions'))
        batch = QWidget()
        bl = QVBoxLayout(batch)
        self.batch_field = self.field_combo(batch=True)
        bl.addWidget(self.batch_field)
        self.template = QLineEdit('{欄位}－{值}')
        self.template.setAccessibleName(tr('Batch naming template'))
        bl.addWidget(QLabel(tr('Naming template: use {欄位} and {值}')))
        bl.addWidget(self.template)
        self.filter = QLineEdit()
        self.filter.setPlaceholderText(tr('Search field values...'))
        self.filter.setClearButtonEnabled(True)
        bl.addWidget(self.filter)
        self.values = QTableWidget(0, 2)
        self.values.setHorizontalHeaderLabels([tr('Select values to create libraries'), tr('Books')])
        self.values.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        bl.addWidget(self.values)
        buttons = QHBoxLayout()
        for text, checked in [(tr('Select visible items'), True), (tr('Deselect all'), False)]:
            button = QPushButton(text)
            button.clicked.connect(lambda unused=False, checked=checked: self.check_values(checked))
            buttons.addWidget(button)
        bl.addLayout(buttons)
        self.tabs.addTab(batch, tr('Batch create by field'))
        self.conflict = QComboBox()
        self.conflict.addItems([tr('If name exists: Skip'), tr('If name exists: Add a number'), tr('If name exists: Update conditions (confirmation required)')])
        layout.addWidget(self.conflict)
        self.conflict.hide()
        self.tabs.setTabVisible(1, False)
        self.tabs.tabBar().hide()
        self.batch_toggle = QPushButton(tr('Batch create...'))
        self.batch_toggle.clicked.connect(self.toggle_batch)
        layout.addWidget(self.batch_toggle)
        self.tabs.currentChanged.connect(lambda index: self.conflict.setVisible(index == 1))
        preview = QPushButton(tr('Preview results (do not save)'))
        preview.clicked.connect(self.preview)
        layout.addWidget(preview)
        self.summary = QLabel(tr('Not previewed yet. Preview again after changing conditions.'))
        layout.addWidget(self.summary)
        self.results = QTableWidget(0, 4)
        self.results.setHorizontalHeaderLabels([tr('Name'), tr('Books'), tr('Action'), tr('Search expression')])
        self.results.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.results.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.results.hide()
        self.details = QCheckBox(tr('Show search expressions and action details'))
        self.details.toggled.connect(self.results.setVisible)
        layout.addWidget(self.details)
        layout.addWidget(self.results)
        self.books = QPlainTextEdit()
        self.books.setReadOnly(True)
        self.books.setPlaceholderText(tr('Book preview (up to 50 books)'))
        self.books.setMaximumHeight(110)
        layout.addWidget(self.books)
        self.activate = QCheckBox(tr('Switch to the library after saving'))
        layout.addWidget(self.activate)
        bottom = QHBoxLayout()
        bottom.addStretch()
        cancel = QPushButton(tr('Cancel'))
        cancel.clicked.connect(self.reject)
        self.create = QPushButton(tr('Create virtual library'))
        self.create.setEnabled(True)
        self.create.clicked.connect(self.create_libraries)
        bottom.addWidget(cancel)
        bottom.addWidget(self.create)
        layout.addLayout(bottom)
        self.batch_field.currentIndexChanged.connect(self.load_values)
        self.filter.textChanged.connect(self.filter_values)
        self.add_condition()
        self.load_values()
        self.refresh_libraries()
        self.libraries.currentItemChanged.connect(self.select_library)
        self.loaded_draft = self.draft_state()

    def refresh_libraries(self):
        self.libraries.blockSignals(True)
        self.libraries.clear()
        item = QListWidgetItem(tr('+ New virtual library'))
        item.setData(Qt.ItemDataRole.UserRole, None)
        self.libraries.addItem(item)
        for name in core.ordered_names(self.db):
            item = QListWidgetItem(name)
            item.setData(Qt.ItemDataRole.UserRole, name)
            self.libraries.addItem(item)
        self.libraries.setCurrentRow(0)
        self.libraries.blockSignals(False)
        self.update_move_buttons()

    def toggle_batch(self):
        batch = self.tabs.currentIndex() == 0
        self.tabs.setTabVisible(1, batch)
        self.tabs.setCurrentIndex(1 if batch else 0)
        self.batch_toggle.setText(tr('Back to single library') if batch else tr('Batch create...'))
        self.libraries.setEnabled(not batch)
        self.delete.setEnabled(not batch and self.editing is not None)
        self.update_move_buttons()
        self.create.setText(tr('Batch create') if batch else tr('Save changes') if self.editing else tr('Create virtual library'))

    def update_move_buttons(self, *args):
        row = self.libraries.currentRow()
        single = self.tabs.currentIndex() == 0
        self.move_up.setEnabled(single and row > 1)
        self.move_down.setEnabled(single and 0 < row < self.libraries.count() - 1)

    def move_library(self, delta):
        row = self.libraries.currentRow()
        target = row + delta
        if self.tabs.currentIndex() != 0 or row < 1 or target < 1 or target >= self.libraries.count():
            return
        try:
            if self.gui.current_db is not self.db:
                raise ValueError(tr('The library changed. Reopen this tool.'))
            expected = [self.libraries.item(i).data(Qt.ItemDataRole.UserRole) for i in range(1, self.libraries.count())]
            names = list(expected)
            names[row - 1], names[target - 1] = names[target - 1], names[row - 1]
            core.save_order(self.db, names, expected)
            # Keep the editor and its unsaved draft intact while moving the same item.
            self.libraries.blockSignals(True)
            item = self.libraries.takeItem(row)
            self.libraries.insertItem(target, item)
            self.libraries.setCurrentItem(item)
            self.libraries.blockSignals(False)
            self.update_move_buttons()
            self.gui.rebuild_vl_tabs()
        except Exception as err:
            error_dialog(self, tr('Cannot move virtual library'), str(err), show=True)

    def select_library(self, item, previous=None):
        if item is None:
            return
        # A switch never writes the draft. Ask before discarding changed inputs.
        if hasattr(self, 'loaded_draft') and self.draft_state() != self.loaded_draft:
            if not question_dialog(self, tr('Switch library'), tr('Discard unsaved changes?'), default_yes=False):
                self.libraries.blockSignals(True)
                self.libraries.setCurrentItem(previous)
                self.libraries.blockSignals(False)
                self.update_move_buttons()
                return
        self.editing = item.data(Qt.ItemDataRole.UserRole)
        self.loaded_search = self.db.new_api.pref('virtual_libraries', {}).get(self.editing)
        self.name.setText(self.editing or '')
        self.name.setReadOnly(False)
        parsed = core.editable_rows(self.loaded_search, self.metadata) if self.editing else []
        if parsed is None:
            self.raw.setPlainText(self.loaded_search)
        else:
            self.populate_conditions(parsed)
            self.raw.clear()
        self.set_editor_mode(parsed is None)
        self.delete.setEnabled(self.editing is not None)
        self.create.setText(tr('Save changes') if self.editing else tr('Create virtual library'))
        self.create.setEnabled(True)
        self.books.clear()
        self.results.setRowCount(0)
        self.summary.setText(tr('After editing conditions, preview matching books or save directly.'))
        self.loaded_draft = self.draft_state()

    def populate_conditions(self, parsed):
        self.conditions.setRowCount(0)
        rows = parsed
        for key, op, value, join in rows:
            self.add_condition()
            row = self.conditions.rowCount() - 1
            field = self.conditions.cellWidget(row, 0)
            field.setCurrentIndex(field.findData(key))
            operator = self.conditions.cellWidget(row, 1)
            operator.setCurrentIndex(operator.findData(op))
            self.conditions.cellWidget(row, 2).setText(value)
            self.conditions.cellWidget(row, 3).setCurrentIndex(1 if join == 'or' else 0)
        if not rows:
            self.add_condition()

    def set_editor_mode(self, advanced):
        self.raw_mode = advanced
        self.advanced.blockSignals(True)
        self.advanced.setChecked(advanced)
        self.advanced.blockSignals(False)
        self.editor_stack.setCurrentIndex(1 if advanced else 0)

    def open_query_helper(self):
        from calibre_plugins.virtual_library_builder.query_helper import QueryHelper
        QueryHelper(self).exec()

    def toggle_advanced(self, advanced):
        if advanced:
            try:
                search = self.inputs()[0][0][1]
            except ValueError as err:
                empty = all(not self.conditions.cellWidget(row, 2).text().strip()
                            for row in range(self.conditions.rowCount()))
                if self.editing or not empty:
                    self.set_editor_mode(False)
                    error_dialog(self, tr('Cannot convert conditions'), str(err), show=True)
                    return
                search = ''
            self.raw.setPlainText(search)
        else:
            parsed = core.editable_rows(self.raw.toPlainText().strip(), self.metadata)
            if parsed is None:
                self.set_editor_mode(True)
                info_dialog(self, tr('Keep advanced editing'), tr('This expression cannot be fully converted to simple conditions. Continue in advanced mode; the original expression is preserved.'), show=True)
                return
            self.populate_conditions(parsed)
        self.set_editor_mode(advanced)

    def delete_library(self):
        name = self.editing
        if name is None or self.tabs.currentIndex() != 0:
            return
        try:
            def check_current():
                if self.gui.current_db is not self.db:
                    raise ValueError(tr('The library changed. Reopen Library Builder.'))
                libraries = self.db.new_api.pref('virtual_libraries', {})
                if name not in libraries or libraries[name] != self.loaded_search:
                    raise ValueError(tr('The selected virtual library changed. Reopen before deleting.'))
            check_current()
            if not question_dialog(self, tr('Delete virtual library'),
                                   tr('Delete "{value0}"? Only virtual library settings are removed, not books. Unsaved changes will also be discarded.').format(value0=escape(name)), default_yes=False):
                return
            check_current()
            self.gui._remove_vl(name, reapply=True)
            self.db.new_api.clear_search_caches()
            self.gui.library_view.model().refresh()
            self.gui.virtual_libraries_changed()
            self.refresh_libraries()
            if hasattr(self, 'loaded_draft'):
                del self.loaded_draft
            self.select_library(self.libraries.currentItem())
            self.summary.setText(tr('Deleted virtual library "') + name + tr('"; books are preserved.'))
        except Exception as err:
            error_dialog(self, tr('Cannot delete virtual library'), str(err), show=True)

    def draft_state(self):
        rows = tuple(tuple(self.conditions.cellWidget(row, col).currentData() if col < 2 else self.conditions.cellWidget(row, col).text()
                           for col in range(3)) for row in range(self.conditions.rowCount()))
        joins = tuple(self.conditions.cellWidget(row, 3).currentData() for row in range(self.conditions.rowCount()))
        return self.name.text(), joins, rows, self.raw.toPlainText(), getattr(self, 'raw_mode', False)

    def field_combo(self, batch=False):
        combo = QComboBox()
        for key, meta in self.metadata.items():
            if not batch or meta['datatype'] in {'text', 'series', 'enumeration'}:
                combo.addItem(str(meta.get('name') or key) + ' (' + key + ')', key)
        index = combo.findData('tags')
        if index >= 0:
            combo.setCurrentIndex(index)
        return combo

    def add_condition(self):
        self.conditions.add_row()

    def update_form_search(self):
        try:
            self.form_search.setPlainText(self.conditions.generated())
        except Exception as err:
            self.form_search.setPlainText(str(err))

    def load_values(self):
        try:
            entries = core.batch_values(self.db, self.batch_field.currentData())
            self.values.setRowCount(len(entries))
            for row, (term, count) in enumerate(entries):
                item = QTableWidgetItem(term)
                item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Unchecked)
                self.values.setItem(row, 0, item)
                count_item = QTableWidgetItem(str(count))
                count_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                self.values.setItem(row, 1, count_item)
            self.filter_values()
        except Exception as err:
            self.summary.setText(str(err))

    def filter_values(self):
        text = self.filter.text().casefold()
        for row in range(self.values.rowCount()):
            self.values.setRowHidden(row, text not in self.values.item(row, 0).text().casefold())

    def check_values(self, checked):
        for row in range(self.values.rowCount()):
            if not checked or not self.values.isRowHidden(row):
                self.values.item(row, 0).setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)

    def inputs(self):
        if self.gui.current_db is not self.db:
            raise ValueError(tr('The library changed. Close and reopen Library Builder.'))
        if self.tabs.currentIndex() == 0:
            if self.editing and self.db.new_api.pref('virtual_libraries', {}).get(self.editing) != self.loaded_search:
                raise ValueError(tr("This library's conditions were changed elsewhere. Reopen it."))
            if self.editing and self.name.text().strip() != self.editing and self.name.text().strip() in self.db.new_api.pref('virtual_libraries', {}):
                raise ValueError(tr('The new name is already used by another virtual library. Choose another.'))
            if getattr(self, 'raw_mode', False):
                search = self.raw.toPlainText().strip()
                if not search:
                    raise ValueError(tr('The search expression cannot be empty.'))
                return [(self.name.text(), search)], 'update' if self.editing else 'skip'
            entries = [(self.name.text(), self.conditions.generated())]
        else:
            field = self.batch_field.currentData()
            template = self.template.text()
            if '{值}' not in template:
                raise ValueError(tr('The batch naming template must contain {值}.'))
            entries = []
            for row in range(self.values.rowCount()):
                item = self.values.item(row, 0)
                if item.checkState() == Qt.CheckState.Checked:
                    term = item.text()
                    name = template.replace('{欄位}', self.metadata[field].get('name') or field).replace('{值}', term)
                    entries.append((name, core.condition(field, self.metadata[field]['datatype'], 'eq', term)))
        return entries, 'update' if self.tabs.currentIndex() == 0 and self.editing else ('skip', 'rename', 'update')[self.conflict.currentIndex()] if self.tabs.currentIndex() == 1 else 'skip'

    def preview(self):
        try:
            self.preview_input = self.inputs()
            self.expected = dict(self.db.new_api.pref('virtual_libraries', {}))
            self.rows = core.plan(self.db, *self.preview_input)
            self.results.setRowCount(len(self.rows))
            ids = set()
            for row, (name, search, count, status) in enumerate(self.rows):
                for col, text in enumerate((name, str(count), {'skip': tr('Skip'), 'update': tr('Update'), 'create': tr('Create')}[status], search)):
                    self.results.setItem(row, col, QTableWidgetItem(text))
                ids.update(self.db.new_api.search(search))
            sample = sorted(ids)[:50]
            self.books.setPlainText('\n'.join(str(self.db.new_api.field_for('title', bid)) + ' — ' + '、'.join(self.db.new_api.field_for('authors', bid)) for bid in sample))
            active = sum(row[3] != 'skip' for row in self.rows)
            if self.tabs.currentIndex() == 0:
                self.summary.setText(tr('{value0} matching books (entire physical library)').format(value0=len(ids)) + (tr('; the name already exists. Select it on the left to edit.') if not active else ''))
            else:
                self.summary.setText(tr('Will create or update {value0} libraries matching {value1} unique books.').format(value0=active, value1=len(ids)))
            return True
        except Exception as err:
            error_dialog(self, tr('Cannot preview'), str(err), show=True)
            return False

    def create_libraries(self):
        try:
            if not self.preview():
                return
            fresh = core.plan(self.db, *self.preview_input)
            if fresh != self.rows:
                raise ValueError(tr('Preview counts or names changed. Preview again.'))
            active = [row for row in self.rows if row[3] != 'skip']
            if not active:
                return
            # The Save button is the confirmation for a single-library edit.
            if self.tabs.currentIndex() == 1:
                message = tr('Create or update {value0} virtual libraries, including {value1} updates. Continue?').format(value0=len(active), value1=sum((row[3] == 'update' for row in active)))
                if not question_dialog(self, tr('Confirm batch save'), message, default_yes=False):
                    return
            if self.inputs() != self.preview_input:
                raise ValueError(tr('Conditions changed during confirmation. Try again.'))
            renamed = self.editing if self.tabs.currentIndex() == 0 and self.editing and active[0][0] != self.editing else None
            core.save(self.db, self.rows, self.expected, rename_from=renamed)
            self.gui.library_view.model().refresh()
            if renamed:
                self.gui.virtual_libraries_changed(renamed=((renamed, active[0][0]),))
            else:
                self.gui.virtual_libraries_changed()
            if self.activate.isChecked() and active:
                self.gui.apply_virtual_library(active[0][0])
            self.accept()
        except Exception as err:
            error_dialog(self, tr('Cannot create'), str(err), show=True)
