from calibre.gui2 import keyboard
from qt.core import Qt


def install_shortcut_translation(texts):
    original_doc = keyboard.Delegate.to_doc
    original_editor = keyboard.Editor.initialize

    def to_doc(delegate, index):
        doc = original_doc(delegate, index)
        node = index.data(Qt.ItemDataRole.UserRole)
        if node is not None:
            source = node.data['name'] if node.is_shortcut else node.data
            translated = texts.get(source, source)
            if translated != source:
                cursor = doc.find(source)
                if not cursor.isNull():
                    cursor.insertText(translated)
        return doc

    def initialize(editor, shortcut, all_shortcuts):
        original_editor(editor, shortcut, all_shortcuts)
        source = shortcut['name']
        translated = texts.get(source, source)
        if translated != source:
            from calibre import prepare_string_for_xml
            editor.header.setText(editor.header.text().replace(source, prepare_string_for_xml(translated), 1))

    keyboard.Delegate.to_doc = to_doc
    keyboard.Editor.initialize = initialize
    return original_doc, original_editor


def restore_shortcut_translation(originals):
    keyboard.Delegate.to_doc, keyboard.Editor.initialize = originals
