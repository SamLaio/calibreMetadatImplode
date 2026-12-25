from html import escape

from calibre.utils.config import JSONConfig
from calibre_plugins.custom_column_layout.i18n import _ as tr
from qt.core import (
    QAbstractItemView, QDialogButtonBox, QGroupBox, QHBoxLayout, QHeaderView, QIcon,
    QLabel, QPushButton, Qt, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)


prefs = JSONConfig('plugins/custom_column_layout')


def options(db):
    saved = prefs.get(db.library_id)
    if not isinstance(saved, dict):
        return [], {}
    order = saved.get('order')
    if not isinstance(order, list) or not all(isinstance(k, str) and k.startswith('#') for k in order):
        order = []
    wrap = saved.get('wrap')
    if not isinstance(wrap, dict):
        return order, {}
    return order, {k: v for k, v in wrap.items()
                   if isinstance(k, str) and k.startswith('#') and isinstance(v, bool)}


class ColumnTree(QTreeWidget):
    def dropEvent(self, event):
        item = self.currentItem()
        super().dropEvent(event)
        if event.isAccepted():
            self.setCurrentItem(item)


class ConfigWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        from calibre_plugins.custom_column_layout.layout import native_order, order_fields, should_wrap

        self.library_id = db.library_id
        self.native = native_order(db)
        self.saved, self.wraps = options(db)
        self.initial = order_fields(self.native, self.saved)

        layout = QVBoxLayout(self)
        group = QGroupBox(tr('Custom Column Layout'))
        layout.addWidget(group, 1)
        box = QVBoxLayout(group)
        hint = QLabel(tr('Drag columns to reorder them. In two-column mode, the left column fills first.')
                      if self.native else tr('This library has no visible custom columns to edit.'))
        hint.setWordWrap(True)
        box.addWidget(hint)

        tree = self.tree = ColumnTree()
        tree.setAccessibleName(group.title())
        metrics = tree.fontMetrics()
        tree.setMinimumSize(metrics.horizontalAdvance('M') * 34, metrics.lineSpacing() * 12)
        tree.setHeaderLabels([tr('Column name'), tr('Lookup name'), tr('Wrap')])
        tree.header().setStretchLastSection(False)
        tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        tree.setRootIsDecorated(False)
        tree.setAlternatingRowColors(True)
        tree.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        box.addWidget(tree, 1)

        buttons = QHBoxLayout()
        box.addLayout(buttons)
        self.up = QPushButton(QIcon.ic('arrow-up.png'), tr('Move up'))
        self.down = QPushButton(QIcon.ic('arrow-down.png'), tr('Move down'))
        self.reset = QPushButton(QIcon.ic('view-refresh.png'), tr('Restore default order'))
        buttons.addWidget(self.up)
        buttons.addWidget(self.down)
        buttons.addStretch()
        buttons.addWidget(self.reset)
        self.up.clicked.connect(lambda: self.move_row(-1))
        self.down.clicked.connect(lambda: self.move_row(1))
        self.reset.clicked.connect(self.restore_order)
        for key in self.initial:
            name = db.field_metadata[key]['name']
            item = QTreeWidgetItem([name, key])
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsDropEnabled)
            item.setToolTip(0, f'<p>{escape(name)}</p>')
            checked = should_wrap(key, db.field_metadata, self.wraps, metrics)
            item.setCheckState(2, Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
            tree.addTopLevelItem(item)
        tree.currentItemChanged.connect(self.update_buttons)
        tree.itemChanged.connect(tree.setCurrentItem)
        tree.model().rowsInserted.connect(self.update_buttons)
        tree.setCurrentItem(tree.topLevelItem(0))
        self.update_buttons()

        info = QLabel(tr('Check Wrap to show the column name above the input field. Long names and comment boxes are checked by default.'))
        info.setWordWrap(True)
        layout.addWidget(info)
        self.note = QLabel(tr('Changes apply the next time you open Edit metadata in this library.'))
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        self.apply_reload = None

    def showEvent(self, event):
        super().showEvent(event)
        from .layout import LayoutButton

        dialog = self.window()
        parent = dialog.parentWidget()
        if self.apply_reload is not None or parent is None:
            return
        button = parent.findChild(LayoutButton, options=Qt.FindChildOption.FindDirectChildrenOnly)
        if getattr(button, 'reload_requested', None) is not False:
            return
        # calibre 將設定面板放在捲動區內，原生按鈕列要等對話框組好才找得到。
        box = dialog.findChild(QDialogButtonBox, options=Qt.FindChildOption.FindDirectChildrenOnly)
        if box is None:
            return
        self.layout_button = button
        self.note.setText(tr('Choose Apply and reload to update the current layout immediately, '
                             'or OK to apply changes the next time you open Edit metadata.'))
        self.apply_reload = QPushButton(QIcon.ic('view-refresh.png'), tr('Apply and reload'))
        self.apply_reload.setAutoDefault(False)
        self.apply_reload.clicked.connect(self.apply_and_reload)
        row = QHBoxLayout()
        dialog.layout().removeWidget(box)
        dialog.layout().addLayout(row)
        row.addWidget(self.apply_reload)
        row.addWidget(box, 1)

    def apply_and_reload(self):
        self.layout_button.reload_requested = True
        self.window().accept()

    def update_buttons(self):
        row = self.tree.currentIndex().row()
        self.up.setEnabled(row > 0)
        self.down.setEnabled(0 <= row < self.tree.topLevelItemCount() - 1)
        self.reset.setEnabled(bool(self.saved) or self.order() != self.native)

    def move_row(self, delta):
        row = self.tree.currentIndex().row()
        item = self.tree.takeTopLevelItem(row)
        self.tree.insertTopLevelItem(row + delta, item)
        self.tree.setCurrentItem(item)

    def restore_order(self):
        self.saved = []
        items = {key: self.tree.takeTopLevelItem(0) for key in self.order()}
        self.tree.addTopLevelItems([items[key] for key in self.native])
        self.tree.setCurrentItem(self.tree.topLevelItem(0))

    def order(self):
        return [self.tree.topLevelItem(i).text(1) for i in range(self.tree.topLevelItemCount())]

    def save_settings(self):
        order = self.order()
        for i, key in enumerate(order):
            self.wraps[key] = self.tree.topLevelItem(i).checkState(2) == Qt.CheckState.Checked
        # 只變更換行選項時，保留暫時隱藏欄位的順序。
        if self.saved and order == self.initial:
            order = self.saved
        elif order == self.native:
            order = []
        prefs[self.library_id] = {'order': order, 'wrap': self.wraps}
