from calibre.gui2 import custom_column_widgets as columns, warning_dialog
from calibre_plugins.custom_column_layout.i18n import _ as tr
from qt.core import QEvent, QGridLayout, QGroupBox, QIcon, QLabel, QPushButton, QSizePolicy, Qt, QWIDGETSIZE_MAX


_installed = {}


def native_order(db):
    return [key for key in columns.get_custom_columns_to_display_in_editor(db)
            if db.field_metadata[key]['is_editable'] and db.field_metadata[key]['datatype'] != 'composite']


def order_fields(native, saved):
    rank = {key: i for i, key in enumerate(dict.fromkeys(saved))}
    return sorted(native, key=lambda key: rank.get(key, len(rank)))


def _label_width(font):
    # 沿用單本編輯預留的欄名寬度，批次與設定清單也採用相同門檻。
    return font.averageCharWidth() * columns.gprefs['edit_metadata_single_cc_label_length'] - font.horizontalAdvance(':')


def _long_name(name, font):
    return font.horizontalAdvance(name + ':') > _label_width(font)


def should_wrap(key, metadata, wrap, font):
    if key in wrap:
        return wrap[key]
    return columns.column_is_comments(key, metadata) or _long_name(metadata[key]['name'], font)


def _comment_label(grid, field, title, above):
    box = field.widgets[0]
    if above and not _long_name(field.col_metadata['name'], box.fontMetrics()):
        box.setTitle(title)
        return
    box.setTitle('')
    label = QLabel()
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setText(title + ':')
    label.setBuddy(getattr(field._tb, 'editor', field._tb))
    label.setToolTip(box.toolTip())
    label.setWordWrap(True)
    grid.removeWidget(box)
    if above:
        grid.addWidget(label, 0, 0, 1, 2)
        grid.addWidget(box, 1, 0, 1, 2)
    else:
        label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        width = _label_width(label.fontMetrics())
        label.setMaximumWidth(width)
        grid.setColumnMinimumWidth(0, width)
        grid.addWidget(label, 0, 0)
        grid.addWidget(box, 0, 1)


def _wrap_labels(layout, fields, metadata, wrap, defaults=None):
    grids = {grid.itemAt(i).widget(): grid for grid in layout.children()
             if isinstance(grid, QGridLayout) for i in range(grid.count())}
    for field in fields:
        widgets = field.widgets
        grid = grids.get(widgets[0])
        if grid is None:
            continue
        key = '#' + field.col_metadata['label']
        checked = should_wrap(key, metadata, wrap, widgets[0].fontMetrics())
        title = columns.label_string(field.col_metadata['name'].replace('&', '&&'))
        if isinstance(widgets[0], QGroupBox):
            _comment_label(grid, field, title, checked)
            continue
        if (not checked and defaults is None) or not isinstance(widgets[0], QLabel):
            continue
        for row in range(0, len(widgets), 2):
            label, editor = widgets[row:row + 2]
            if not label.text():
                continue
            grid.removeWidget(label)
            grid.removeWidget(editor)
            if not checked:
                text, fmt, width, policy, word_wrap, alignment = defaults[label]
                label.setTextFormat(fmt)
                label.setText(text)
                label.setMaximumWidth(width)
                label.setSizePolicy(policy)
                label.setWordWrap(word_wrap)
                label.setAlignment(alignment)
                grid.setColumnMinimumWidth(0, width)
                grid.addWidget(label, row, 0)
                grid.addWidget(editor, row, 1)
                continue
            suffix = ''
            if row:
                suffix = _(' index') if field.col_metadata['datatype'] == 'series' else ': ' + _('tags to remove')
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setText(title + suffix + ':')
            label.setMaximumWidth(QWIDGETSIZE_MAX)
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            label.setWordWrap(True)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            if not row:
                grid.setColumnMinimumWidth(0, 0)
            grid.addWidget(label, row, 0, 1, 2)
            grid.addWidget(editor, row + 1, 0, 1, 2)


def _positions(keys, metadata, two_column):
    # calibre 9.21 的註解占九列，末尾連續註解在較長的一欄下方重新分欄。
    spans = [9 if columns.column_is_comments(k, metadata) else 1 for k in keys]
    split = len(spans)
    while split and spans[split - 1] == 9:
        split -= 1
    base = 0
    for start, end, rounding in ((0, split, 1), (split, len(keys), 0)):
        turn = base + (sum(spans[start:end]) + rounding) // 2
        row = bottom = base
        col = 0
        for key, span in zip(keys[start:end], spans[start:end]):
            if not metadata[key]['is_editable'] or metadata[key]['datatype'] == 'composite':
                continue
            yield key, (row, col, span, 1)
            row += span
            bottom = max(bottom, row)
            if two_column and not col and row >= turn:
                col, row = 1, base
        base = bottom


def _reload(dialog, defaults):
    from .settings import options

    page = getattr(dialog, 'custom_metadata_widgets_parent', None)
    fields = getattr(dialog, 'custom_metadata_widgets', None)
    if (not page or not isinstance(fields, list) or not fields
            or not callable(getattr(dialog, 'set_custom_metadata_tab_order', None))
            or not callable(getattr(dialog, 'use_two_columns_for_custom_metadata', None))):
        return False
    db, layout = dialog.db, page.layout()
    order, wrap = options(db)
    keys = order_fields(columns.get_custom_columns_to_display_in_editor(db), order)
    positions = dict(_positions(keys, db.field_metadata, dialog.use_two_columns_for_custom_metadata()))
    if not isinstance(layout, QGridLayout) or layout.count() != len(fields) + 1:
        return False
    spacer = layout.itemAt(len(fields)).spacerItem()
    by_key = {'#' + f.col_metadata['label']: f for f in fields}
    if spacer is None or by_key.keys() != positions.keys() or len(by_key) != len(fields):
        return False
    grids = {}
    for i, (key, field) in enumerate(by_key.items()):
        grid = layout.itemAt(i).layout()
        widgets = field.widgets
        if (not isinstance(grid, QGridLayout) or not widgets or any(grid.indexOf(w) < 0 for w in widgets)
                or layout.getItemPosition(i)[2:] != positions[key][2:]):
            return False
        if isinstance(widgets[0], QGroupBox):
            if len(widgets) != 1 or not hasattr(field, '_tb'):
                return False
            if grid.count() != 1 and (grid.count() != 2 or not isinstance(grid.itemAt(0).widget(), QLabel)):
                return False
        elif grid.count() != len(widgets) or len(widgets) % 2 or any(w not in defaults for w in widgets[::2]):
            return False
        grids[key] = grid

    while layout.count():
        layout.takeAt(0)
    for row in range(layout.rowCount()):
        layout.setRowStretch(row, 0)
    for col in range(layout.columnCount()):
        layout.setColumnStretch(col, 0)
    bottom = 0
    for key, (row, col, span, width) in positions.items():
        grid = grids[key]
        box = by_key[key].widgets[0]
        if isinstance(box, QGroupBox) and grid.count() == 2:
            label = grid.itemAt(0).widget()
            grid.removeWidget(label)
            label.setParent(None)
            label.deleteLater()
            grid.removeWidget(box)
            grid.setColumnMinimumWidth(0, 0)
            grid.addWidget(box, 0, 0, 1, 2)
        layout.addLayout(grid, row, col, span, width)
        layout.setColumnStretch(col, 100)
        if span > 1:
            for i in range(row, row + span):
                layout.setRowStretch(i, 100)
        bottom = max(bottom, row + span)
    layout.addItem(spacer, bottom, 0, 1, 1)
    layout.setRowStretch(bottom, 100)
    fields[:] = [by_key[k] for k in positions]
    _wrap_labels(layout, fields, db.field_metadata, wrap, defaults)
    dialog.set_custom_metadata_tab_order()
    return True


class LayoutButton(QPushButton):
    def __init__(self, page, configure, fields):
        dialog = page.parentWidget()
        super().__init__(QIcon.ic('config.png'), tr('Column layout'), dialog)
        self.setAutoDefault(False)
        self.configure = configure
        self.defaults = {
            label: (label.text(), label.textFormat(), label.maximumWidth(), label.sizePolicy(),
                    label.wordWrap(), label.alignment())
            for field in fields for label in field.widgets[::2] if isinstance(label, QLabel)
        }
        self.clicked.connect(self.open_settings)
        self.hide()
        page.installEventFilter(self)

    def eventFilter(self, page, event):
        if event.type() == QEvent.Type.Show:
            # 其他版面會在建立欄位後插入下載按鈕，等頁面顯示再定位。
            dialog = self.parentWidget()
            row = dialog.button_box_layout
            if row.indexOf(self) < 0:
                row.insertWidget(row.indexOf(dialog.data_files_button) + 1, self)
            self.show()
        elif event.type() == QEvent.Type.Hide:
            self.hide()
        return False

    def open_settings(self):
        self.reload_requested = False
        try:
            dialog = self.parentWidget()
            if self.configure(dialog) and self.reload_requested and not _reload(dialog, self.defaults):
                warning_dialog(dialog, self.text(), tr('Layout settings saved. Reopen Edit metadata to see the changes.'), show=True)
        finally:
            self.reload_requested = None


def _wrap_page(module, original, configure):
    def populate(layout, db, *args, **kwargs):
        if module not in _installed or _installed[module][0] is not populate:
            return original(layout, db, *args, **kwargs)
        from .settings import options
        order, wrap = options(db)
        native = columns.get_custom_columns_to_display_in_editor
        target = db

        def ordered(db):
            if db is not target or columns.get_custom_columns_to_display_in_editor is not ordered:
                return native(db)
            # 取得本頁清單後即還原，避免建立控制項期間影響其他畫面。
            columns.get_custom_columns_to_display_in_editor = native
            return order_fields(native(db), order)

        if order:
            columns.get_custom_columns_to_display_in_editor = ordered
        try:
            result = original(layout, db, *args, **kwargs)
        finally:
            if columns.get_custom_columns_to_display_in_editor is ordered:
                columns.get_custom_columns_to_display_in_editor = native
        page = kwargs.get('parent')
        if configure and page and result[0] and isinstance(page.parentWidget(), module.MetadataSingleDialogBase):
            LayoutButton(page, configure, result[0])
        if result[0]:
            _wrap_labels(layout, result[0], db.field_metadata, wrap)
        return result

    return populate


def install(configure=None):
    from calibre.gui2.dialogs import metadata_bulk
    from calibre.gui2.metadata import single

    for module in (single, metadata_bulk):
        if module not in _installed:
            original = module.populate_metadata_page
            wrapper = _wrap_page(module, original, configure if module is single else None)
            _installed[module] = wrapper, original
            module.populate_metadata_page = wrapper


def uninstall():
    for module, (wrapper, original) in _installed.items():
        if module.populate_metadata_page is wrapper:
            module.populate_metadata_page = original
    _installed.clear()
