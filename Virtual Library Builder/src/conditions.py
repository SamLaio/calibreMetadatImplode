from calibre_plugins.virtual_library_builder.i18n import _ as tr
from qt.core import QTableWidget, QComboBox, QLineEdit, QPushButton, QHeaderView, pyqtSignal
from calibre_plugins.virtual_library_builder import core


class ConditionsTable(QTableWidget):
    changed = pyqtSignal()

    def __init__(self, metadata):
        super().__init__(0, 5)
        self.metadata = metadata
        self.setHorizontalHeaderLabels([tr('Field'), tr('Comparison'), tr('Value / days'), tr('Combine with previous'), ''])
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.horizontalHeader().moveSection(3, 0)
        self.horizontalHeaderItem(3).setToolTip(tr('Use Start group and End group to control parentheses. AND/OR connects conditions or groups.'))

    def update_joins(self):
        self.horizontalHeaderItem(3).setToolTip(tr('Use Start group and End group to control parentheses. AND/OR connects conditions or groups.'))
        previous = None
        for row in range(self.rowCount()):
            key = self.cellWidget(row, 0).currentData()
            join = self.cellWidget(row, 3)
            enabled = row > 0 and key != ')' and previous != '('
            join.setEnabled(enabled)
            if not enabled:
                blocked = join.blockSignals(True)
                join.setCurrentIndex(0)
                join.blockSignals(blocked)
            previous = key

    def add_row(self):
        row = self.rowCount()
        self.insertRow(row)
        field = QComboBox()
        field.addItem(tr('( Start group'), '(')
        field.addItem(tr(') End group'), ')')
        field.insertSeparator(2)
        for key, meta in self.metadata.items():
            field.addItem(str(meta.get('name') or key) + ' (' + key + ')', key)
        field.setCurrentIndex(max(3, field.findData('tags')))
        op = QComboBox()
        value = QLineEdit()
        remove = QPushButton(tr('Remove'))
        join = QComboBox()
        join.addItem(tr('Intersection AND'), 'and')
        join.addItem(tr('Union OR'), 'or')
        join.setEnabled(row > 0)
        join.currentIndexChanged.connect(lambda *args: self.changed.emit())
        for col, widget in enumerate((field, op, value, join, remove)):
            self.setCellWidget(row, col, widget)
        def update_ops():
            key = field.currentData()
            if key in ('(', ')'):
                op.blockSignals(True)
                op.clear()
                op.addItem(tr('Group delimiter'), 'group')
                op.blockSignals(False)
                op.setEnabled(False)
                value.setEnabled(False)
                value.setPlaceholderText('')
                value.clear()
                self.update_joins()
                self.changed.emit()
                return
            op.setEnabled(True)
            datatype = self.metadata[field.currentData()]['datatype']
            pairs = [(tr('Equals'), 'eq'), (tr('Does not equal'), 'ne')]
            if datatype in core.TEXT_TYPES:
                pairs += [(tr('Contains'), 'contains'), (tr('Does not contain'), 'not_contains'), (tr('Regular expression'), 'regex')]
            elif datatype != 'bool':
                pairs += [(tr('Greater than / after'), 'gt'), (tr('Less than / before'), 'lt'), (tr('Greater than or equal'), 'ge'), (tr('Less than or equal'), 'le')]
            if datatype == 'datetime':
                pairs += [(tr('Last N days'), 'recent_days'), (tr('More than N days ago'), 'older_days'), (tr('Today'), 'today'), (tr('Yesterday'), 'yesterday'), (tr('This month'), 'thismonth'), (tr('This year'), 'thisyear')]
            if datatype != 'bool':
                pairs += [(tr('Empty'), 'empty'), (tr('Not empty'), 'not_empty')]
            op.blockSignals(True)
            op.clear()
            for text, key in pairs:
                op.addItem(text, key)
            op.blockSignals(False)
            self.update_joins()
            update_value()
        def update_value():
            if field.currentData() in ('(', ')'):
                value.setEnabled(False)
                self.changed.emit()
                return
            operator = op.currentData()
            datatype = self.metadata[field.currentData()]['datatype']
            value.setEnabled(operator not in ('today', 'yesterday', 'thismonth', 'thisyear', 'empty', 'not_empty'))
            value.setPlaceholderText(tr('Days, for example 30') if operator in ('recent_days', 'older_days') else 'YYYY-MM-DD' if datatype == 'datetime' else tr('Yes / No') if datatype == 'bool' else tr('0-5 stars') if datatype == 'rating' else tr('Enter a value'))
            self.changed.emit()
        def remove_row():
            for index in range(self.rowCount()):
                if self.cellWidget(index, 0) is field:
                    self.removeRow(index)
                    self.update_joins()
                    self.changed.emit()
                    break
        field.currentIndexChanged.connect(update_ops)
        op.currentIndexChanged.connect(update_value)
        value.textChanged.connect(lambda *args: self.changed.emit())
        remove.clicked.connect(remove_row)
        update_ops()

    def generated(self):
        terms = []
        for row in range(self.rowCount()):
            field, op, value = [self.cellWidget(row, col) for col in range(3)]
            key = field.currentData()
            terms.append(key if key in ('(', ')') else core.advanced_condition(key, self.metadata[key]['datatype'], op.currentData(), value.text()))
        joins = [self.cellWidget(row, 3).currentData() for row in range(self.rowCount())]
        return core.explicit_expression(terms, joins)
