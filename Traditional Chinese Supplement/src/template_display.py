from html import escape


CATEGORIES = {
    'Relational': '關係比較',
    'String manipulation': '字串操作',
    'Arithmetic': '算術運算',
    'Recursion': '遞迴',
    'List manipulation': '清單操作',
    'List lookup': '清單查詢',
    'Get values from metadata': '從中繼資料取得值',
    'Iterate over values': '逐一處理各值',
    'Boolean': '布林值',
    'Formatting values': '格式化數值',
    'Case changes': '大小寫轉換',
    'Date functions': '日期函式',
    'Database functions': '資料庫函式',
    'URL functions': '網址函式',
    'GUI functions': '圖形介面函式',
}


def translate_widget(widget, draw_combo):
    cls = type(widget)
    if (cls.__module__ == 'calibre.utils.formatter_functions'
            and cls.__qualname__ == 'BuiltinShowDialog.evaluate.<locals>.HTMLDialog'
            and widget.windowTitle() == 'Template output'):
        widget.setWindowTitle('範本輸出')


def hint(watched, event):
    dialog = watched.window()
    if (type(dialog).__module__ != 'calibre.gui2.dialogs.template_dialog'
            or type(dialog).__name__ != 'TemplateDialog'
            or watched is not getattr(dialog, 'func_type', None) or not watched.isReadOnly()):
        return
    from calibre.utils.formatter_functions import formatter_functions
    name = dialog.current_function_name
    function = formatter_functions().get_builtins_and_aliases().get(name)
    if (type(function).__module__ != 'calibre.utils.formatter_functions'
            or function is not dialog.builtins.get(name) or function.category not in CATEGORIES):
        return
    text = '分類：' + CATEGORIES[function.category]
    if function.aliases:
        text += '<br>別名：' + ', '.join(escape(alias) + '()' for alias in (*function.aliases, function.name))
    return text
