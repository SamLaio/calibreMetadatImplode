"""Field-aware actions for a word in the cloud."""
from calibre_plugins.tag_cloud.i18n import _ as tr
from datetime import datetime, timezone
from html import escape
from copy import deepcopy

from qt.core import (QMenu, QDialog, QVBoxLayout, QLabel, QDialogButtonBox,
                     QLineEdit, QComboBox, QDateEdit, QDate, QPlainTextEdit, QDoubleSpinBox, Qt)
from calibre.gui2 import error_dialog, question_dialog
from calibre_plugins.tag_cloud import editing
from calibre_plugins.tag_cloud.core import field_terms


class ValueDialog(QDialog):
    def __init__(self, panel, api, field, term, ids):
        super().__init__(panel)
        self.setWindowTitle(tr('Edit') + (api.field_metadata[field]['name'] or field))
        self.kind = editing.datatype(api, field)
        self.field = field
        values = api.all_field_for(field, ids)
        self.original = deepcopy(values)
        raw = next(iter(values.values()))
        initial = term if api.field_metadata[field].get('is_multiple') else raw
        if field == 'identifiers':
            initial = raw[term.split(':', 1)[0]]
        layout = QVBoxLayout(self)
        label = QLabel(tr('There are {value0} books in the current scope; only values matching "{value1}" will change.').format(value0=len(ids), value1=term))
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        layout.addWidget(label)
        if self.kind == 'bool':
            self.editor = QComboBox(self)
            self.editor.addItems([tr('No'), tr('Yes')])
            self.editor.setCurrentIndex(1 if raw else 0)
        elif self.kind == 'enumeration':
            self.editor = QComboBox(self)
            self.editor.addItems(api.field_metadata[field]['display']['enum_values'])
            self.editor.setCurrentText(str(initial))
        elif self.kind == 'datetime':
            self.editor = QDateEdit(QDate(raw.year, raw.month, raw.day), self)
            self.editor.setDisplayFormat('yyyy-MM-dd')
            self.editor.setCalendarPopup(True)
        elif self.kind == 'rating':
            self.editor = QDoubleSpinBox(self)
            self.editor.setRange(0, 5)
            self.editor.setSingleStep(0.5)
            self.editor.setDecimals(1)
            self.editor.setSuffix(tr(' stars'))
            self.editor.setValue(raw / 2)
        elif self.kind == 'comments':
            layout.addWidget(QLabel(tr('Full original comments (HTML preserved; edit here instead of replacing with the cloud summary):')))
            self.editor = QPlainTextEdit(self)
            self.editor.setPlainText(str(raw))
        else:
            self.editor = QLineEdit(str(initial), self)
            if self.kind in ('int', 'float'):
                self.editor.setPlaceholderText(tr('Enter an integer') if self.kind == 'int' else tr('Enter a number'))
        self.editor.setAccessibleName(tr('New field value'))
        layout.addWidget(self.editor)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.resize(520, 240)

    def value(self):
        if self.kind == 'bool':
            return self.editor.currentIndex() == 1
        if self.kind == 'enumeration':
            return self.editor.currentText()
        if self.kind == 'datetime':
            date = self.editor.date()
            return datetime(date.year(), date.month(), date.day(), tzinfo=timezone.utc)
        if self.kind == 'rating':
            rating = self.editor.value() * 2
            if abs(rating - round(rating)) > 0.00001:
                raise ValueError(tr('Ratings must use half-star increments.'))
            return int(round(rating))
        if self.kind == 'comments':
            return self.editor.toPlainText()
        text = self.editor.text()
        if self.kind == 'int':
            return int(text)
        if self.kind == 'float':
            return float(text)
        return text


def make_menu(panel, term):
    db = panel.action.gui.current_db
    api = db.new_api
    field = panel.field.currentData()
    ids = set(panel.term_books.get(term, ()))
    name = api.field_metadata[field]['name'] or field
    menu = QMenu(panel.cloud)
    menu.setToolTipsVisible(True)
    menu.addSection((name + '：' + term).replace('&', '&&'))
    edit = menu.addAction(tr('Edit') + name + '…')
    edit.setData('edit')
    remove = menu.addAction(tr('Remove') + name + '…')
    remove.setData('remove')
    reason = editing.readonly_reason(api, field)
    if not ids:
        reason = tr('No books match this term anymore. Refresh first.')
    if reason:
        edit.setEnabled(False)
        remove.setEnabled(False)
        edit.setToolTip(reason)
        remove.setToolTip(reason)
    elif editing.datatype(api, field) == 'comments' and len(set(api.all_field_for(field, ids).values())) > 1:
        edit.setEnabled(False)
        edit.setToolTip(tr('This summary represents different full comments. Edit books individually.'))
    if field == 'title':
        remove.setEnabled(False)
        remove.setToolTip(tr('A title cannot be empty. Use Edit title instead.'))
    edit.triggered.connect(lambda: edit_term(panel, term, field, db, ids))
    remove.triggered.connect(lambda: edit_term(panel, term, field, db, ids, remove=True))
    return menu


def show_menu(panel, position):
    anchor = panel.cloud.anchorAt(position)
    if not anchor.startswith('tag:'):
        return
    try:
        term = panel.names[int(anchor[4:])]
    except (ValueError, IndexError):
        return
    make_menu(panel, term).exec(panel.cloud.viewport().mapToGlobal(position))


def edit_term(panel, term, field, db, ids, remove=False):
    committed = False
    try:
        if panel.action.gui.current_db is not db or panel.field.currentData() != field:
            raise ValueError(tr('The library or field changed. Reopen the context menu.'))
        api = db.new_api
        reason = editing.readonly_reason(api, field)
        if reason:
            raise ValueError(reason)
        value = None
        if not remove:
            dialog = ValueDialog(panel, api, field, term, ids)
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            value = dialog.value()
        change = editing.prepare(api, field, term, ids, value, remove)
        if not remove and change.before != dialog.original:
            raise ValueError(tr('Field contents changed during editing. Nothing was written; refresh and try again.'))
        label = api.field_metadata[field]['name'] or field
        verb = tr('Remove') if remove else tr('Edit')
        preview = tr('Clear this value') if remove else '、'.join(field_terms(change.value, editing.datatype(api, field)))
        if len(preview) > 240:
            preview = preview[:240] + tr('... (the full original was shown in the editor)')
        message = (tr('About to {value0} "{value2}" for {value1} books in the current scope.\nOriginal term: {value3}\nNew value: {value4}\nOther fields and other values in multi-value fields will be preserved.').format(value0=verb, value1=len(change.before), value2=label, value3=term, value4=preview))
        if field == 'authors' and remove:
            message += tr('\nIf no author remains after removal, it will be set to "Unknown".')
        if editing.datatype(api, field) == 'series':
            message += tr('\nEditing preserves series indices; removing a series resets the indices to 1.')
        if not question_dialog(panel, verb + label, '<p>' + escape(message).replace('\n', '<br>') + '</p>', default_yes=False):
            return
        if panel.action.gui.current_db is not db or panel.field.currentData() != field:
            raise ValueError(tr('The library or field changed during confirmation. Nothing was written.'))
        changed = editing.apply(api, change)
        committed = True
        if term in panel.selected:
            panel.selected.remove(term)
            if not remove:
                new_terms = ([term.split(':', 1)[0] + ':' + str(change.value)] if field == 'identifiers'
                             else field_terms(change.value, editing.datatype(api, field)))
                actual = {word for raw in api.all_field_for(field, ids).values()
                          for word in field_terms(raw, editing.datatype(api, field))}
                for candidate in new_terms:
                    word = next((word for word in actual if word.casefold() == candidate.casefold()), None)
                    if word is not None and word not in panel.selected:
                        panel.selected.append(word)
        model = panel.action.gui.library_view.model()
        model.refresh_ids(list(changed))
        model.research()
        panel.action.gui.tags_view.recount()
        panel.reload()
        panel.apply_search()
    except Exception as error:
        message = tr('Data was saved, but refreshing the interface failed. Refresh manually.') if committed else tr('Cannot complete the operation.')
        error_dialog(panel, tr('Edit cloud metadata'), message, det_msg=str(error), show=True)
