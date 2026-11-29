"""Quick metadata lookup using the existing calibre library search."""
from calibre_plugins.virtual_library_builder.i18n import _ as tr
import re
from qt.core import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton, QCheckBox, Qt
from calibre.gui2 import error_dialog
from calibre_plugins.virtual_library_builder import core


def find_fields(db):
    return {key: meta for key, meta in core.fields(db).items()
            if meta['datatype'] in {'text', 'series', 'enumeration'}}


def quick_query(metadata, field, text, exact=False):
    text = text.strip()
    if not text:
        return ''
    def isbn_query():
        value = re.sub(r'[\s-]', '', text).upper()
        if not re.fullmatch(r'[0-9X]+', value):
            raise ValueError(tr('Enter ISBN digits, optionally with hyphens and a trailing X.'))
        return 'identifiers:' + core.quote('=isbn:' + ('=' if exact else '') + value)
    if field == 'isbn':
        return isbn_query()
    operator = 'eq' if exact else 'contains'
    if field != '*':
        if field not in metadata:
            raise ValueError(tr('This field is not available in the current library.'))
        return core.condition(field, metadata[field]['datatype'], operator, text)
    terms = [core.condition('all', 'text', operator, text)]
    if re.fullmatch(r'[0-9Xx\s-]+', text):
        terms.append(isbn_query())
    return core.expression(terms, any_match=True) if len(terms) > 1 else terms[0]


class QuickFind(QDialog):
    def __init__(self, gui):
        super().__init__(gui, Qt.WindowType.Window)
        self.gui = gui
        self.db = gui.current_db
        self.metadata = find_fields(self.db)
        self.setWindowTitle(tr('Quick Find'))
        self.setModal(False)
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.resize(620, 190)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr('Search all fields by default. Choose a specific field to narrow the search. The current virtual library scope is preserved.')))
        row = QHBoxLayout()
        self.field = QComboBox()
        self.field.setAccessibleName(tr('Search field'))
        self.field.addItem(tr('All fields'), '*')
        for key in ('authors', 'title', 'isbn', 'series', 'publisher'):
            if key == 'isbn':
                self.field.addItem('ISBN', key)
            elif key in self.metadata:
                self.field.addItem(str(self.metadata[key].get('name') or key), key)
        for key, meta in self.metadata.items():
            if key not in ('authors', 'title', 'series', 'publisher'):
                self.field.addItem(str(meta.get('name') or key) + ' (' + key + ')', key)
        row.addWidget(self.field)
        self.text = QLineEdit()
        self.text.setAccessibleName(tr('Search text'))
        self.text.setPlaceholderText(tr('Enter text and press Enter to search...'))
        self.text.setClearButtonEnabled(True)
        self.text.returnPressed.connect(self.search)
        row.addWidget(self.text, 1)
        search = QPushButton(tr('Search'))
        search.setAutoDefault(False)
        search.clicked.connect(self.search)
        row.addWidget(search)
        layout.addLayout(row)
        self.exact = QCheckBox(tr('Exact match (default: Contains)'))
        options = QHBoxLayout()
        options.addWidget(self.exact)
        options.addStretch()
        self.filter_button = QPushButton(tr('Condition Filter'))
        self.filter_button.setAutoDefault(False)
        self.filter_button.clicked.connect(self.open_condition_filter)
        options.addWidget(self.filter_button)
        layout.addLayout(options)
        self.status = QLabel(tr('Each search replaces the search bar. Search with empty text to clear the filter; the current virtual library scope is preserved.'))
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        bottom = QHBoxLayout()
        shortcut = QPushButton(tr('Shortcut settings...'))
        shortcut.setAutoDefault(False)
        shortcut.clicked.connect(self.configure_shortcut)
        bottom.addWidget(shortcut)
        bottom.addStretch()
        close = QPushButton(tr('Close'))
        close.setAutoDefault(False)
        close.clicked.connect(self.close)
        bottom.addWidget(close)
        layout.addLayout(bottom)
        self.text.setFocus()

    def search(self):
        try:
            if self.gui.current_db is not self.db:
                raise ValueError(tr('The library changed. Reopen Quick Find.'))
            query = quick_query(self.metadata, self.field.currentData(), self.text.text(), self.exact.isChecked())
            self.db.new_api.search(query)
            self.gui.search.set_search_string(query)
            self.status.setText(tr('Search applied. You can use the book list or continue searching.') if query else tr('Search cleared. The current virtual library scope is preserved.'))
        except Exception as err:
            error_dialog(self, tr('Cannot find'), str(err), show=True)

    def open_condition_filter(self):
        try:
            if self.gui.current_db is not self.db:
                raise ValueError(tr('The library changed. Reopen Quick Find.'))
            dialog = self.gui.iactions['Virtual Library Builder'].show_filter()
            if isinstance(dialog, QDialog) and dialog.isVisible():
                self.close()
        except Exception as err:
            error_dialog(self, tr('Cannot open Condition Filter'), str(err), show=True)

    def configure_shortcut(self):
        self.gui.iactions['Preferences'].do_config(initial_plugin=('Advanced', 'Keyboard'), close_after_initial=True)
