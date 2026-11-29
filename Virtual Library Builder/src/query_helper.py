"""A local, visual helper for native calibre search expressions."""
from calibre_plugins.virtual_library_builder.i18n import _ as tr
from qt.core import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QPlainTextEdit, QDialogButtonBox, Qt, QInputDialog,
)
from calibre.gui2 import error_dialog
from calibre_plugins.virtual_library_builder import core
from calibre_plugins.virtual_library_builder.conditions import ConditionsTable


class QueryHelper(QDialog):
    def __init__(self, editor=None, gui=None):
        super().__init__(editor if editor is not None else gui)
        if editor is None:
            self.setWindowFlags(Qt.WindowType.Window)
            self.setWindowModality(Qt.WindowModality.NonModal)
            self.setModal(False)
        self.editor = editor
        self.gui = editor.gui if editor is not None else gui
        self.db = self.gui.current_db
        self.metadata = core.fields(self.db)
        if editor is None:
            if not hasattr(self.gui, '_library_builder_filter_states'):
                self.gui._library_builder_filter_states = {}
            self.session_states = self.gui._library_builder_filter_states
            self.library_key = self.db.library_id
        self.original_search = self.gui.search.currentText() if editor is None else None
        self.last_applied_search = self.original_search
        self.setWindowTitle(tr('Condition Filter') if editor is None else tr('Advanced Condition Builder'))
        self.resize(760, 440)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr('Search preserves the current virtual library scope. Use "Create library" to save the combined conditions separately.') if editor is None else tr('Choose fields and conditions to generate a search expression. Returning it only updates the editor, not the virtual library.')))
        self.table = ConditionsTable(self.metadata)
        layout.addWidget(self.table)
        add = QPushButton(tr('+ Add condition'))
        add.clicked.connect(self.table.add_row)
        condition_buttons = QHBoxLayout()
        condition_buttons.addWidget(add, 1)
        self.regenerate_button = QPushButton(tr('Generate from menus'))
        self.regenerate_button.clicked.connect(lambda: self.update_output(force=True))
        condition_buttons.addWidget(self.regenerate_button)
        self.clear_button = QPushButton(tr('Clear conditions'))
        self.clear_button.clicked.connect(self.clear_conditions)
        condition_buttons.addWidget(self.clear_button)
        layout.addLayout(condition_buttons)
        self.output = QPlainTextEdit()
        self._generated_text = ''
        self.output.setAccessibleName(tr('Editable search expression'))
        self.output.setPlaceholderText(tr('Generate conditions above, then edit the search expression here.'))
        self.output.setMaximumHeight(70)
        layout.addWidget(self.output)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.apply_button = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.apply_button.setText(tr('Apply search') if editor is None else tr('Return expression'))
        buttons.accepted.connect(self.apply_expression)
        if editor is None:
            buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr('Close'))
        buttons.rejected.connect(self.reject)
        bottom = QHBoxLayout()
        if editor is None:
            self.create_library_button = QPushButton(tr('Create library'))
            self.create_library_button.clicked.connect(self.create_library)
            bottom.addWidget(self.create_library_button)
        bottom.addStretch()
        bottom.addWidget(buttons)
        layout.addLayout(bottom)
        self.output.textChanged.connect(self.output_changed)
        self.table.changed.connect(self.update_output)
        self.table.add_row()
        if editor is None:
            self.restore_filter_state()

    def generated(self):
        return self.output.toPlainText().strip()

    def output_changed(self):
        available = bool(self.generated())
        self.apply_button.setEnabled(available)
        if self.editor is None:
            self.create_library_button.setEnabled(available)
        self.status.setText(tr('The expression below is used for search and library creation. You can edit it directly.'))

    def update_output(self, *args, force=False):
        edited = self.generated() != self._generated_text
        try:
            expression = self.table.generated()
            self.regenerate_button.setEnabled(True)
            if edited and not force:
                self.status.setText(tr('Menu conditions changed. Your edited expression is preserved; use Generate from menus to replace it.'))
                return
            self._generated_text = expression.strip()
            self.output.setPlainText(expression)
            self.output_changed()
        except Exception as err:
            self.regenerate_button.setEnabled(False)
            if not edited or force:
                self._generated_text = ''
                self.output.clear()
                self.output_changed()
                self.status.setText(str(err))
            else:
                self.status.setText(tr('Menu conditions are incomplete. The edited expression below is still used.'))

    def composed_search(self):
        if self.gui.current_db is not self.db:
            raise ValueError(tr('The library changed. Reopen this tool.'))
        if self.editor is None and self.gui.search.currentText() != self.last_applied_search:
            raise ValueError(tr('The search bar changed. Reopen Condition Filter.'))
        result = self.generated()
        self.db.new_api.search(result)
        return result

    def create_library(self):
        try:
            search = self.composed_search()
            scope = (self.db.data.get_base_restriction(), self.db.data.get_search_restriction())
            expected = dict(self.db.new_api.pref('virtual_libraries', {}))
            name, accepted = QInputDialog.getText(self, tr('Create library'), tr('Virtual library name (1-40 characters):'))
            if not accepted:
                return
            name = name.strip()
            if self.composed_search() != search or scope != (self.db.data.get_base_restriction(), self.db.data.get_search_restriction()):
                raise ValueError(tr('Conditions or virtual library scope changed. Try again.'))
            if name in expected:
                raise ValueError(tr('The name already exists. Choose another; existing libraries will not be overwritten.'))
            scope_terms = [term for term in scope if term]
            full_search = core.expression([*scope_terms, search]) if scope_terms else search
            rows = core.plan(self.db, [(name, full_search)])
            core.save(self.db, rows, expected)
            self.gui.library_view.model().refresh()
            self.gui.virtual_libraries_changed()
            self.save_filter_state()
            self.status.setText(tr('Created virtual library "') + name + tr('". The current search and scope are unchanged.'))
        except Exception as err:
            error_dialog(self, tr('Cannot create library'), str(err), show=True)

    def apply_expression(self):
        try:
            result = self.composed_search()
            if self.editor is None:
                self.gui.search.set_search_string(result)
                self.last_applied_search = self.gui.search.currentText()
                self.save_filter_state()
                self.status.setText(tr('Search applied. You can keep editing; closing the window keeps the current search.'))
            else:
                self.editor.raw.setPlainText(result)
                self.accept()
        except Exception as err:
            error_dialog(self, tr('Cannot apply search') if self.editor is None else tr('Cannot return search expression'), str(err), show=True)

    def save_filter_state(self):
        if self.editor is not None or self.gui.current_db is not self.db:
            return
        rows = []
        for row in range(self.table.rowCount()):
            field, op, value, join = [self.table.cellWidget(row, col) for col in range(4)]
            rows.append([field.currentData(), op.currentData(), value.text(), join.currentData()])
        self.session_states[self.library_key] = {
            'rows': rows,
            'expression': self.output.toPlainText(),
            'base': self.original_search, 'last_applied': self.last_applied_search,
        }

    def restore_filter_state(self):
        state = self.session_states.get(self.library_key, {})
        if not isinstance(state, dict):
            return
        rows = state.get('rows')
        if not isinstance(rows, list):
            return
        self.table.setRowCount(0)
        restored_joins = []
        for saved in rows:
            if not isinstance(saved, (list, tuple)) or len(saved) != 4:
                continue
            key, operator, value, join = saved
            if (key not in self.metadata and key not in ('(', ')')) or not isinstance(value, str):
                continue
            self.table.add_row()
            row = self.table.rowCount() - 1
            field, op = [self.table.cellWidget(row, col) for col in range(2)]
            field.setCurrentIndex(field.findData(key))
            index = op.findData(operator)
            if index < 0:
                self.table.removeRow(row)
                continue
            op.setCurrentIndex(index)
            self.table.cellWidget(row, 2).setText(value)
            restored_joins.append((row, join))
        if not self.table.rowCount():
            self.table.add_row()
        self.table.update_joins()
        for row, join in restored_joins:
            widget = self.table.cellWidget(row, 3)
            widget.setCurrentIndex(1 if widget.isEnabled() and join == 'or' else 0)
        if state.get('last_applied') == self.original_search:
            self.original_search = state.get('base', self.original_search)
        self.update_output(force=True)
        expression = state.get('expression')
        if isinstance(expression, str):
            self.output.setPlainText(expression)
            self.output_changed()

    def clear_conditions(self):
        if self.gui.current_db is not self.db:
            error_dialog(self, tr('Cannot clear conditions'), tr('The library changed. Reopen this tool.'), show=True)
            return
        if self.editor is None:
            current = self.gui.search.currentText()
            if current == self.last_applied_search and current != self.original_search:
                self.gui.search.set_search_string(self.original_search)
            self.original_search = self.gui.search.currentText()
            self.last_applied_search = self.original_search
        self._generated_text = ''
        self.output.clear()
        self.table.setRowCount(0)
        self.table.add_row()
        self.save_filter_state()
        self.status.setText(tr('Conditions cleared; the original or manually edited search is preserved.'))

    def reject(self):
        self.save_filter_state()
        super().reject()

    def closeEvent(self, event):
        self.save_filter_state()
        super().closeEvent(event)
