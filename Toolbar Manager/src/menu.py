from qt.core import (QDialog, QDialogButtonBox, QGridLayout, QIcon, QLabel, QListWidget,
                     QListWidgetItem, QMenu, QPushButton, QTimer, QToolButton, Qt)
from calibre_plugins.toolbar_manager.i18n import _ as tr


class PluginMenu(QMenu):
    def __init__(self, parent, plugins, names, edit):
        super().__init__(parent)
        self.split_actions = set()
        for name in names:
            if name is None:
                self.addSeparator()
                continue
            plugin = plugins[name]
            action = plugin.qaction
            self.addAction(action)
            if action.menu() and plugin.popup_type != QToolButton.ToolButtonPopupMode.InstantPopup:
                self.split_actions.add(action)
        self.addSeparator()
        self.addAction(QIcon.ic('config.png'), tr('Edit menu')).triggered.connect(edit)

    def mouseReleaseEvent(self, event):
        point = event.position().toPoint()
        action = self.actionAt(point)
        if event.button() == Qt.MouseButton.LeftButton and action in self.split_actions and action.isEnabled():
            rect = self.actionGeometry(action)
            distance = point.x() - rect.left() if self.isRightToLeft() else rect.right() - point.x()
            if distance >= max(24, rect.height()):
                self.close()
                QTimer.singleShot(0, action.trigger)
                return
        super().mouseReleaseEvent(event)


class MenuEditor(QDialog):
    def __init__(self, parent, plugins, names):
        super().__init__(parent)
        self.setWindowTitle(tr('Toolbar Manager') + ' — ' + tr('Edit menu'))
        self.resize(740, 480)
        self.plugins = plugins
        self.available = QListWidget()
        self.selected = QListWidget()
        layout = QGridLayout(self)
        layout.addWidget(QLabel(tr('Available plugins')), 0, 0)
        layout.addWidget(QLabel(tr('Plugins in menu')), 0, 2)
        layout.addWidget(self.available, 1, 0, 4, 1)
        layout.addWidget(self.selected, 1, 2, 4, 1)
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(2, 1)
        layout.setRowStretch(1, 1)
        layout.setRowStretch(4, 1)
        for name in names:
            self.append_item(self.selected, name)
        for name in plugins:
            if name not in names:
                self.append_item(self.available, name)
        self.available.setSortingEnabled(True)
        self.available.sortItems()
        self.available.itemDoubleClicked.connect(self.add_item)
        self.selected.itemDoubleClicked.connect(self.remove_item)
        for label, tip, callback, row, column in (
                ('▶', tr('Add'), self.add_item, 2, 1),
                ('◀', tr('Remove'), self.remove_item, 3, 1),
                ('▲', tr('Move up'), lambda: self.move_item(-1), 1, 3),
                ('▼', tr('Move down'), lambda: self.move_item(1), 4, 3)):
            button = QPushButton(label)
            button.setFixedWidth(40)
            button.setToolTip(tip)
            button.setAccessibleName(tip)
            button.clicked.connect(callback)
            layout.addWidget(button, row, column, Qt.AlignmentFlag.AlignTop if row == 1 else Qt.AlignmentFlag.AlignBottom)
        separator = QPushButton(tr('Add separator'))
        separator.clicked.connect(lambda: self.append_item(self.selected, None))
        layout.addWidget(separator, 5, 0)
        standard = QDialogButtonBox.StandardButton
        buttons = QDialogButtonBox(standard.Save | standard.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons, 5, 2, 1, 2)

    def append_item(self, target, name):
        if name is None:
            item = QListWidgetItem('────────────')
        else:
            action = self.plugins[name].qaction
            item = QListWidgetItem(action.icon(), action.text().replace('&', '') or name)
            item.setToolTip(name)
        item.setData(Qt.ItemDataRole.UserRole, name)
        target.addItem(item)

    def add_item(self):
        item = self.available.takeItem(self.available.currentRow())
        if item is not None:
            self.selected.addItem(item)
            self.selected.setCurrentItem(item)

    def remove_item(self):
        item = self.selected.takeItem(self.selected.currentRow())
        if item is not None and item.data(Qt.ItemDataRole.UserRole) is not None:
            self.available.addItem(item)
            self.available.setCurrentItem(item)

    def move_item(self, delta):
        row = self.selected.currentRow()
        if row >= 0 and 0 <= row + delta < self.selected.count():
            self.selected.insertItem(row + delta, self.selected.takeItem(row))
            self.selected.setCurrentRow(row + delta)

    def names(self):
        return [self.selected.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.selected.count())]
