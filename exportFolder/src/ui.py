from calibre_plugins.export_folder.i18n import _ as tr
from functools import partial
from pathlib import Path

from calibre.ebooks import BOOK_EXTENSIONS
from calibre.ebooks.metadata.book.base import Metadata
from calibre.gui2 import choose_dir, error_dialog, gprefs
from calibre.gui2.actions import InterfaceAction
from calibre.gui2.save import Saver
from calibre.library.save_to_disk import config, get_path_components
from calibre.utils.config import JSONConfig
from qt.core import (
    QAbstractItemView, QComboBox, QDialog, QDialogButtonBox, QGridLayout, QHBoxLayout,
    QHeaderView, QLabel, QListWidget, QMenu, QPlainTextEdit, QPushButton, Qt,
    QTableWidget, QTableWidgetItem, QVBoxLayout,
)


prefs = JSONConfig('plugins/export_folder')
prefs.defaults['destinations'] = []
DEFAULT_TEMPLATE = '{title} - {authors}'
DEFAULT_FORMATS = 'EPUB > PDF'


def destinations():
    for entry in prefs['destinations']:
        yield (*entry, DEFAULT_TEMPLATE, DEFAULT_FORMATS) if len(entry) == 2 else entry


class TemplateVariable(QLabel):
    def __init__(self, field, editor, parent):
        super().__init__('{' + field + '}', parent)
        self.editor = editor
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tr('Double-click to insert a variable'))

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.editor.insertPlainText(self.text())
            self.editor.setFocus()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)


class FormatPriorityDialog(QDialog):
    def __init__(self, parent, formats):
        super().__init__(parent)
        self.setWindowTitle(tr('Edit format priority'))
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr('Use the first available format from top to bottom. Drag to reorder.'), self))
        self.priority = QListWidget(self)
        self.priority.addItems([fmt.strip().upper() for fmt in formats.split('>') if fmt.strip()])
        self.priority.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        layout.addWidget(self.priority)

        controls = QHBoxLayout()
        layout.addLayout(controls)
        self.candidates = QComboBox(self)
        self.candidates.addItems(sorted({fmt.upper() for fmt in BOOK_EXTENSIONS}))
        controls.addWidget(self.candidates, 1)
        add = QPushButton(tr('Add format'), self)
        add.clicked.connect(self.add_format)
        controls.addWidget(add)
        remove = QPushButton(tr('Remove format'), self)
        remove.clicked.connect(self.remove_format)
        controls.addWidget(remove)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            parent=self,
        )
        self.confirm = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.confirm.setEnabled(self.priority.count() > 0)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def add_format(self):
        fmt = self.candidates.currentText()
        if fmt not in self.formats():
            self.priority.addItem(fmt)
            self.priority.setCurrentRow(self.priority.count() - 1)
            self.confirm.setEnabled(True)

    def remove_format(self):
        row = self.priority.currentRow()
        if row >= 0:
            self.priority.takeItem(row)
        self.confirm.setEnabled(self.priority.count() > 0)

    def formats(self):
        return [self.priority.item(row).text() for row in range(self.priority.count())]


class DestinationsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle(tr('Manage export folders'))
        self.resize(960, 360)
        layout = QVBoxLayout(self)
        self.table = QTableWidget(0, 4, self)
        self.table.setHorizontalHeaderLabels([tr('Menu name'), tr('Output path'), tr('Output template'), tr('Format priority')])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(2, 200)
        self.table.setColumnWidth(3, 145)
        layout.addWidget(self.table)
        tools = QHBoxLayout()
        for label, callback in (
            (tr('Add'), self.add_destination),
            (tr('Browse…'), self.browse),
            (tr('Delete'), self.remove_destination),
        ):
            button = QPushButton(label, self)
            button.clicked.connect(callback)
            tools.addWidget(button)
        tools.addStretch()
        layout.addLayout(tools)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel,
            parent=self,
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(tr('Save'))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr('Cancel'))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        for entry in destinations():
            self.append_row(*entry)

    def append_row(self, name, folder, template=DEFAULT_TEMPLATE, formats=DEFAULT_FORMATS):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for column, value in enumerate((name, folder)):
            self.table.setItem(row, column, QTableWidgetItem(value))
        for column, value, edit in (
            (2, template, self.edit_template),
            (3, formats, self.edit_formats),
        ):
            button = QPushButton(value.replace('&', '&&'), self.table)
            button.setProperty('value', value)
            button.clicked.connect(partial(self.edit_cell, button, edit))
            self.table.setCellWidget(row, column, button)
        return row

    def edit_cell(self, button, edit):
        self.table.setCurrentIndex(self.table.indexAt(button.pos()))
        edit(button)

    def edit_template(self, button):
        gui = self.parent()
        selected = gui.library_view.get_selected_ids()
        book_id = selected[0] if selected else 1
        metadata = (gui.current_db.new_api.get_metadata(book_id) if selected
                    else Metadata(tr('Sample title'), [tr('Sample author')]))
        opts = config().parse()
        dialog = QDialog(self)
        dialog.setWindowTitle(tr('Edit output template'))
        dialog.resize(560, 0)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(tr('Use {title} for the title, {authors} for authors, and / to create subfolders.'), dialog))
        editor = QPlainTextEdit(button.property('value'), dialog)
        editor.setAccessibleName(tr('Output template'))
        editor.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        editor.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        margins = editor.contentsMargins()
        editor.setFixedHeight(
            3 * editor.fontMetrics().lineSpacing() + margins.top() + margins.bottom()
            + round(2 * editor.document().documentMargin())
        )
        layout.addWidget(editor)
        preview = QLabel(dialog)
        preview.setTextFormat(Qt.TextFormat.PlainText)
        preview.setWordWrap(True)
        layout.addWidget(preview)
        layout.addWidget(QLabel(tr('Available variables (double-click to insert)'), dialog))
        fields = QGridLayout()
        layout.addLayout(fields)
        for index, (field, description) in enumerate((
            ('title', tr('Title')), ('authors', tr('Authors')),
            ('author_sort', tr('Author sort')), ('series', tr('Series')),
            ('series_index', tr('Series index')), ('id', tr('Library book ID')),
            ('isbn', 'ISBN'), ('languages', tr('Language')),
            ('publisher', tr('Publisher')), ('pubdate', tr('Publication date')),
            ('pages', tr('Pages')), ('rating', tr('Rating')),
            ('tags', tr('Tags')), ('timestamp', tr('Date added')),
            ('last_modified', tr('Last modified')), (tr('#column_name'), tr('Custom column lookup name')),
        )):
            row, column = divmod(index, 2)
            token = TemplateVariable(field, editor, dialog)
            fields.addWidget(token, row, column * 2)
            fields.addWidget(QLabel(description, dialog), row, column * 2 + 1)
        fields.setColumnStretch(1, 1)
        fields.setColumnStretch(3, 1)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            parent=dialog,
        )
        confirm = buttons.button(QDialogButtonBox.StandardButton.Ok)
        confirm.setText(tr('OK'))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr('Cancel'))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        def update_preview():
            opts.template = editor.toPlainText().strip()
            confirm.setEnabled(bool(opts.template))
            if not opts.template:
                preview.setText(tr('Enter an output template.'))
                return
            try:
                path = '/'.join(get_path_components(opts, metadata, book_id, 200))
            except Exception:
                preview.setText(tr('Cannot preview this template.'))
            else:
                preview.setText(tr('Filename preview (without extension)\n{value0}').format(value0=path))

        editor.textChanged.connect(update_preview)
        update_preview()
        if dialog.exec():
            value = editor.toPlainText().strip()
            button.setProperty('value', value)
            button.setText(value.replace('&', '&&'))

    def edit_formats(self, button):
        dialog = FormatPriorityDialog(self, button.property('value'))
        if dialog.exec():
            value = ' > '.join(dialog.formats())
            button.setProperty('value', value)
            button.setText(value)

    def add_destination(self):
        row = self.append_row('', '')
        self.table.setCurrentCell(row, 0)
        self.table.editItem(self.table.item(row, 0))

    def browse(self):
        row = self.table.currentRow()
        if row < 0:
            return
        folder = choose_dir(self, 'export-folder-destination', tr('Choose export folder'))
        if folder:
            self.table.item(row, 1).setText(folder)

    def remove_destination(self):
        row = self.table.currentRow()
        if row >= 0:
            self.table.removeRow(row)

    def accept(self):
        entries = []
        names = set()
        for row in range(self.table.rowCount()):
            name = self.table.item(row, 0).text().strip()
            folder = self.table.item(row, 1).text().strip()
            template = self.table.cellWidget(row, 2).property('value')
            formats = self.table.cellWidget(row, 3).property('value')
            if not name or name.casefold() in names or not Path(folder).is_absolute():
                error_dialog(
                    self, tr('Cannot save settings'),
                    tr('Row {value0} needs a unique name and an absolute folder path.').format(value0=row + 1),
                    show=True,
                )
                return
            names.add(name.casefold())
            entries.append([name, folder, template, formats])
        prefs['destinations'] = entries
        super().accept()


class ExportFolderAction(InterfaceAction):
    name = 'Export Folder'
    action_spec = (tr('Export to…'), 'save.png', tr('Export selected books to a preset folder'), None)
    action_type = 'current'
    dont_add_to = frozenset({'context-menu-device', 'toolbar-device'})

    def genesis(self):
        self.menu = QMenu(self.gui)
        self.qaction.setMenu(self.menu)
        self.qaction.triggered.connect(self.manage_destinations)
        self.rebuild_menu()

    def location_selected(self, loc):
        self.qaction.setEnabled(loc == 'library')

    def initialization_complete(self):
        if prefs.get('context_menu_configured'):
            return
        changed = False
        for suffix in ('', '-split', '-cover-browser'):
            key = 'action-layout-context-menu' + suffix
            actions = list(gprefs[key])
            if self.name in actions:
                continue
            index = actions.index('Remove Books') if 'Remove Books' in actions else len(actions)
            actions.insert(index, self.name)
            gprefs[key] = tuple(actions)
            changed = True
        if changed:
            self.gui.build_context_menus()
        prefs['context_menu_configured'] = True

    def rebuild_menu(self):
        self.menu.clear()
        for name, folder, template, formats in destinations():
            action = self.menu.addAction(name.replace('&', '&&'))
            action.triggered.connect(partial(self.export, name, folder, template, formats))
        if prefs['destinations']:
            self.menu.addSeparator()
        self.menu.addAction(tr('Manage export folders…'), self.manage_destinations)

    def manage_destinations(self):
        if DestinationsDialog(self.gui).exec():
            self.rebuild_menu()

    def export(self, name, folder, template, formats, checked=False):
        if self.gui.current_view() is not self.gui.library_view:
            return
        try:
            path = Path(folder).resolve(strict=True)
            library = Path(self.gui.current_db.library_path).resolve()
            if not path.is_dir() or path.is_relative_to(library):
                raise ValueError(tr('Choose a folder outside the library.'))
        except (OSError, RuntimeError, ValueError) as err:
            error_dialog(self.gui, tr('Cannot export'), f'{name}\n{folder}\n{err}', show=True)
            return
        priority = tuple(fmt.strip().lower() for fmt in formats.split('>'))

        class DestinationSaver(Saver):
            def __init__(self, book_ids, db, opts, root, parent=None, pool=None):
                opts.template = template
                opts.formats = 'all'
                opts.save_cover = opts.write_opf = opts.save_extra_files = False
                super().__init__(book_ids, db, opts, root, parent=parent, pool=pool)

            def collect_data(self, book_id):
                super().collect_data(book_id)
                metadata, components, available = self.collected_data[book_id]
                chosen = next((fmt for fmt in priority if fmt in available), None)
                if chosen is None:
                    del self.collected_data[book_id]
                    self.errors[book_id].append(('critical', tr('No formats match the export priority ({value0}).').format(value0=formats)))
                    return
                self.collected_data[book_id] = (metadata, components, {chosen})

        self.gui.iactions['Save To Disk'].save_to_disk(
            checked, path=str(path), saver_class=DestinationSaver,
        )
