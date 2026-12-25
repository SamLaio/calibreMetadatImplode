from calibre.utils.localization import _
from qt.core import QFont, QTextBrowser


GRAMMAR = 'calibre.gui2.tweak_book.grammar'
TTS = 'calibre.gui2.tweak_book.tts'
CHECK_ERRORS = {
    'The grammar checking worker process crashed': '文法檢查背景程序異常終止',
    'Failed to start the grammar checking worker process': '無法啟動文法檢查背景程序',
}
SUGGEST_ERROR = 'Failed to start the grammar suggestions worker process'
FFML_ERRORS = {
    '*Template documentation markup error*:': '範本說明文件的標記有誤',
    'Showing the documentation in English because of the FFML error:': '因發生 FFML 錯誤，改以英文顯示說明文件：',
    'Documentation containing the error:': '說明文件包含錯誤：',
}


def translate_widget(widget, draw_combo):
    cls = type(widget)
    if cls.__module__ == GRAMMAR and cls.__name__ == 'GrammarCheck':
        draw_combo(widget.issues_view, issue_description)
    elif cls.__module__ == TTS and cls.__name__ == 'Progress':
        if widget.current_stage == 'Updating book internals' and widget.stage_label.text() == '<b>Updating book internals':
            widget.stage_label.setText('<b>正在更新書籍內部結構')
        elif widget.current_stage == _('Converting text to speech'):
            count, total = widget.bar.value(), widget.bar.maximum()
            if widget.detail_label.text() == f'Sentence: {count} of {total}':
                widget.detail_label.setText(f'句子：第 {count} 句，共 {total} 句')
    elif (cls.__module__ == 'calibre.gui2.tts.download' and cls.__name__ == 'ProgressBar'
          and widget.desc == widget.la.text() == 'Vocabulary'):
        # 下載視窗也供其他資源共用，只翻譯文法模型清單列出的詞彙檔。
        from calibre.gui2.tts.download import DownloadResources
        from calibre.utils.grammar.models import grammar_metadata
        window = widget.window()
        if type(window) is not DownloadResources or widget not in window.bars:
            return
        for model in grammar_metadata()['models'].values():
            for files in model['variants'].values():
                vocab = files['tokenizer']
                if widget.qurl.toString() == vocab['url'] and widget.expected_sha256 == vocab['sha256']:
                    widget.la.setText('詞彙')
                    return


def issue_description(index, text):
    if (index.column() == 2 and text == 'Possible error, found by the neural network'
            and type(index.model()).__module__ == GRAMMAR and type(index.model()).__name__ == 'IssuesModel'):
        row = index.model().issue_for_row(index.row())
        if row and row.issue.source == 'model' and row.issue.rule_id == 'NEURAL_NETWORK':
            return '神經網路偵測到可能的錯誤'
    return text


def grammar_error(text, template, error):
    from calibre_plugins.traditional_chinese_supplement.editor_strings import EDITOR_TEXT
    return text in (_(template).format(error), EDITOR_TEXT[template].format(error))


def hint(watched, event):
    view = watched.parentWidget()
    cls = type(view)
    if cls.__module__ == GRAMMAR and cls.__name__ == 'SuggestionsWidget':
        if (watched is view.status and view.error == SUGGEST_ERROR
                and grammar_error(watched.text(), 'Generating suggestions failed with error: {}', SUGGEST_ERROR)):
            return '無法啟動文法建議背景程序'
    elif cls.__module__ == 'calibre.gui2.dialogs.message_box' and cls.__name__ == 'MessageBox' and watched is view.msg:
        parent = type(view.parentWidget())
        if parent.__module__ == TTS and parent.__name__ == 'TTSEmbed':
            if (view.windowTitle().endswith(_('Text-to-speech narration failed'))
                    and watched.text() == 'Only the EPUB format has support for embedding speech overlay audio'):
                return '只有 EPUB 格式支援嵌入與文字同步的朗讀音訊'
        elif parent.__module__ == GRAMMAR and parent.__name__ == 'GrammarCheck':
            error = view.det_msg.toPlainText().partition('\n')[0]
            if error in CHECK_ERRORS and grammar_error(watched.text(), 'Checking the grammar failed with error: {}', error):
                return CHECK_ERRORS[error]
    elif isinstance(view, QTextBrowser) and watched is view.viewport() and view.isReadOnly():
        dialog = view.window()
        if type(dialog).__module__ != 'calibre.gui2.dialogs.template_dialog':
            return
        if type(dialog).__name__ == 'TemplateDialog' and view is dialog.documentation:
            name = dialog.current_function_name
            if name not in dialog.builtins or dialog.all_functions.get(name) is not dialog.builtins[name]:
                return
        elif type(dialog).__name__ != 'DocViewer' or view is not dialog.doc_viewer_widget:
            return
        # FFML 產生的錯誤為獨立的紅色粗體片段，不能僅憑說明內文判斷。
        cursor = view.cursorForPosition(event.pos())
        it = cursor.block().begin()
        while not it.atEnd():
            fragment = it.fragment()
            if fragment.contains(cursor.position()):
                fmt = fragment.charFormat()
                if fmt.fontWeight() == QFont.Weight.Bold and fmt.foreground().color().name() == '#ff0000':
                    return FFML_ERRORS.get(fragment.text())
                break
            it += 1
