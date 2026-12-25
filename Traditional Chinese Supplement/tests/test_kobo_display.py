import sys
import unittest
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_translation import ROOT, TranslationTests, ui
from calibre.constants import numeric_version
from calibre.db.legacy import LibraryDatabase
from calibre.devices.kobo.driver import KOBOTOUCH
from calibre.devices.kobo.kobotouch_config import TemplateConfig
from calibre_plugins.traditional_chinese_supplement import kobo_display
from qt.core import QAbstractButton, QGroupBox, QLabel, QLineEdit, QSpinBox, QStyleOptionViewItem, QTimer, Qt


@unittest.skipUnless(numeric_version == (9, 21, 0), '使用 calibre 9.21.0 的 Kobo 設定介面')
class KoboDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        TranslationTests.setUpClass()
        cls.app = TranslationTests.app

    def snapshot(self, widget):
        css = widget.tab4.modify_css_options
        dev = css.dev_list
        settings = widget.commit()
        return deepcopy((
            {key: settings[key] for key in settings.defaults},
            [(x.isChecked(), x.shortcut().toString()) for x in widget.findChildren(QAbstractButton)],
            [(x.value(), x.isEnabled()) for x in widget.findChildren(QSpinBox)],
            [x.text() for x in widget.findChildren(QLineEdit)],
            [(x.name, x.template) for x in widget.findChildren(TemplateConfig)],
            [(dev.item(i).text(), dev.item(i).data(Qt.ItemDataRole.UserRole)) for i in range(dev.count())],
            dev.currentRow(), css.css_edit.toPlainText(), widget.currentIndex(),
        ))

    def validation(self, editor):
        previous = editor.t.text()
        editor.t.setText('{')
        result = []

        def inspect_error():
            dialog = self.app.activeModalWidget()
            try:
                result.append((dialog.windowTitle(), dialog.msg.text(), dialog.det_msg.toPlainText(),
                               [x.text() for x in dialog.findChildren(QLabel) if x.text().endswith('的範本無效')]))
            finally:
                dialog.reject()

        QTimer.singleShot(10, inspect_error)
        self.assertFalse(editor.validate())
        self.assertEqual(editor.t.text(), '{')
        editor.t.setText(previous)
        return result[0]

    def test_display_only(self):
        folder = self.enterContext(TemporaryDirectory(dir=ROOT / 'dist'))
        db = self.enterContext(closing(LibraryDatabase(folder)))
        gui = SimpleNamespace(current_db=db, library_view=SimpleNamespace(get_selected_ids=lambda: []))
        self.enterContext(patch('calibre.gui2.ui.get_gui', return_value=gui))
        widget = KOBOTOUCH(None).config_widget()
        self.addCleanup(widget.close)
        widget.show()
        widget.setCurrentWidget(widget.tab4)
        css = widget.tab4.modify_css_options
        css.setChecked(True)
        dev = css.dev_list
        css.css_edit.setPlainText('/* All models */ p { color: teal; }')
        dev.setCurrentRow(1)
        css.css_edit.setPlainText('/* Lower estimate */ div { margin: 1em; }')
        dev.setCurrentRow(0)
        meta = widget.tab2.metadata_options
        meta.series_index_template_edit.t.setText('Hyphenation {series_index}')
        editors = (meta.bookstats_timetoread_upper_template_edit, meta.bookstats_timetoread_lower_template_edit)
        original_errors = [self.validation(x) for x in editors]
        self.app.processEvents()
        before = self.snapshot(widget)
        original_delegate = dev.itemDelegate()
        translator = ui.TranslationFilter()
        with patch.object(ui, 'get_lang', return_value='zh_TW'):
            translator.start()
        try:
            translator.translate_safely(widget)
            self.app.processEvents()
            self.assertEqual(widget.tabText(widget.indexOf(widget.tab3)), '斷字')
            texts = {x.text() for cls in (QLabel, QAbstractButton) for x in widget.findChildren(cls)}
            texts.update(x.title() for x in widget.findChildren(QGroupBox))
            self.assertFalse(set(kobo_display.LABELS.values()) - texts)
            self.assertEqual(css.clear_button.shortcut().toString(), 'Alt+C')
            opt = QStyleOptionViewItem()
            dev.itemDelegate().initStyleOption(opt, dev.model().index(0, 0))
            self.assertEqual(opt.text, '所有型號')
            self.assertEqual(dev.item(0).text(), 'All models')
            for editor, original, label in zip(editors, original_errors, ('預估上限', '預估下限')):
                current = self.validation(editor)
                self.assertEqual(original[:3], current[:3])
                self.assertEqual(current[3], [label + '的範本無效'])
            self.assertEqual(before, self.snapshot(widget))
            self.assertFalse(translator.failures)
            dev.setCurrentRow(1)
            self.assertEqual(css.css_edit.toPlainText(), '/* Lower estimate */ div { margin: 1em; }')
        finally:
            translator.stop()
        self.assertIs(dev.itemDelegate(), original_delegate)


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(KoboDisplayTests))
    raise SystemExit(not result.wasSuccessful())
