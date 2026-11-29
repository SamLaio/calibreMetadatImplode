from calibre_plugins.skip_ascii_text.i18n import _ as tr
try:
    from qt.core import (QCheckBox, QDialog, QDialogButtonBox, QFormLayout,
                         QGroupBox, QLabel, QVBoxLayout, QWidget)
except ImportError:
    from PyQt5.Qt import (QCheckBox, QDialog, QDialogButtonBox, QFormLayout,
                          QGroupBox, QLabel, QVBoxLayout, QWidget)

from calibre.utils.config import JSONConfig
from calibre_plugins.skip_ascii_text.icons import create_icon


prefs = JSONConfig('plugins/Skip Ascii Text Plugin')
prefs.defaults['SKIP_ASCII_TEXT'] = True


class ConfigWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        title = QLabel(tr('Chinese filenames, unchanged'), self)
        font = title.font()
        font.setPointSizeF(font.pointSizeF() + 4)
        font.setBold(True)
        title.setFont(font)
        layout.addWidget(title)
        subtitle = QLabel(tr('Keep Chinese filename characters instead of converting them to pinyin.'), self)
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)
        self.enabled = QCheckBox(tr('Preserve original filename characters'), self)
        self.enabled.setChecked(prefs['SKIP_ASCII_TEXT'])
        layout.addWidget(self.enabled)
        self.status = QLabel(self)
        self.status.setWordWrap(True)
        self.enabled.toggled.connect(self.update_preview)
        layout.addWidget(self.status)
        example = QGroupBox(tr('Filename preview'), self)
        fields = QFormLayout(example)
        fields.setSpacing(12)
        fields.addRow(tr('Original title'), QLabel(tr('The Bookshop Mystery'), example))
        self.result = QLabel(example)
        fields.addRow(tr('Result'), self.result)
        layout.addWidget(example)
        note = QLabel(tr('Applied immediately after Save. Existing filenames are not renamed automatically.'), self)
        note.setWordWrap(True)
        layout.addWidget(note)
        layout.addStretch()
        self.setMinimumWidth(max(480, self.enabled.sizeHint().width() + 100,
                                 title.sizeHint().width() + 40))
        self.update_preview(self.enabled.isChecked())

    def update_preview(self, enabled):
        self.status.setText(tr('Original characters such as Chinese will be preserved.') if enabled else tr('The original filename transliteration will be used.'))
        self.result.setText(tr('The Bookshop Mystery') if enabled else 'Shu Dian Guai Wen')

    def save_settings(self):
        prefs['SKIP_ASCII_TEXT'] = self.enabled.isChecked()


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr('Preserve original characters'))
        self.setWindowIcon(create_icon())
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 20)
        layout.setSpacing(20)
        self.settings = ConfigWidget()
        layout.addWidget(self.settings)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel, self)
        self.buttons.button(QDialogButtonBox.Save).setText(tr('Save'))
        self.buttons.button(QDialogButtonBox.Cancel).setText(tr('Cancel'))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self.adjustSize()
        self.setMinimumSize(self.sizeHint())
