import builtins
import sys

from calibre.constants import numeric_version
from calibre.utils import localization
from calibre_plugins.traditional_chinese_supplement import ai_display, shared_921
from calibre_plugins.traditional_chinese_supplement.process_text import install_worker_translation
from calibre_plugins.traditional_chinese_supplement.catalog_921 import GUI_TEXT
from calibre_plugins.traditional_chinese_supplement.official import OFFICIAL
from calibre_plugins.traditional_chinese_supplement.preferences import HOVER_TEXT, RULE_HELP, SUFFIXES, TEXT


# A Chinese label alone is ambiguous for these commands.
BY_SOURCE = {
    ('Test author mapping rules', '編輯作者對應規則'): '測試作者對應規則',
    ('You must specify a value for the CSS property to match', '您必須指定要比對的CSS屬性'): '請指定要比對的 CSS 屬性值',
    ('Metadata reader', '詮釋資料'): '中繼資料讀取器',
    ('No embeddable fonts found', '未發現內嵌字體'): '找不到可嵌入的字型',
    ('Apply', '儲存'): '套用',
    ('Catalog', '分類'): '書目',
    ('Catalogs', '分類'): '書目',
}


CONTEXT = {
    ('name of a character in a story', '&Name:'): '姓名(&N)：',
    ('keyboard shortcuts', 'Miscellaneous'): '雜項',
    ('mark books matching search result instead of filtering them', 'Highlight'): '醒目標示',
    ('type of annotation', 'Highlight'): '劃記',
    ('book store in the Get books calibre feature', 'Store'): '書店',
}


def native_pgettext(original):
    def translate(context, msg):
        value = original(context, msg)
        # 缺少特定情境的譯文時，calibre 可能回傳一般譯文，例如把書店譯成「儲存」。
        replacement = CONTEXT.get((context, msg))
        if replacement and value in (msg, localization.default_translator.gettext(msg)):
            if sys._getframe(1).f_globals.get('__name__', '').startswith('calibre.gui2.'):
                return replacement
        return value
    return translate


def native_gettext(original, editor=False):
    if editor:
        from calibre_plugins.traditional_chinese_supplement.editor_strings import EDITOR_TEXT

    def translate(text, *args):
        value = original(text, *args)
        module = sys._getframe(1).f_globals.get('__name__', '')
        missing = value == text or (args and value == args[0])
        if not editor and missing and not args and numeric_version == (9, 21, 0) and module.startswith('calibre.ai.'):
            return ai_display.gettext_for(module, text) or value
        if module == 'calibre.utils.formatter_functions':
            return shared_921.FUNCTION_HELP.get(text, value) if missing and not args else value
        if module == 'calibre.srv.code':
            return shared_921.BROWSE_HELP.get(text, value) if missing and not args else value
        if editor:
            if not module.startswith('calibre.gui2.tweak_book'):
                return value
        elif not module.startswith('calibre.gui2.'):
            return value
        # 這些模組會將譯文當作欄名或控制項的實際選項。
        if module.startswith(('calibre.gui2.custom_column', 'calibre.gui2.preferences.create_custom_column',
                              'calibre.gui2.preferences.columns', 'calibre.gui2.preferences.tweaks')):
            return value
        replacement = BY_SOURCE.get((text, value), OFFICIAL.get(value))
        # 僅在原譯缺漏時補上完整訊息，不改寫書名或已格式化的欄位值。
        if replacement is None and missing:
            if editor:
                return EDITOR_TEXT.get(value, value)
            replacement = (GUI_TEXT.get(value) or TEXT.get(value) or HOVER_TEXT.get(value)
                           or RULE_HELP.get(value) or SUFFIXES.get(value))
        return value if replacement is None else replacement
    return translate


def replace_imports(name, original, replacement):
    # 範本函式說明另以 xlated 匯入，部分模組在外掛啟動前就已載入。
    for module_name, module in tuple(sys.modules.items()):
        if module is None or not (
                module_name.startswith('calibre.gui2.') or module_name in ai_display.CONFIG_MODULES
                or module_name in ('calibre.utils.formatter_functions', 'calibre.srv.code')):
            continue
        if vars(module).get(name) is original:
            setattr(module, name, replacement)
        if module_name == 'calibre.utils.formatter_functions' and name == '_' and vars(module).get('xlated') is original:
            module.xlated = replacement


def install_native_text(editor=False):
    # Translate format strings before calibre supplies filenames, counts and titles.
    hooks = [install_worker_translation()]
    server = sys.modules.get('calibre.srv.code')
    descriptions = getattr(server, 'BROWSE_FIELD_DESCRIPTIONS', None)
    if descriptions:
        server.BROWSE_FIELD_DESCRIPTIONS = {
            k: shared_921.BROWSE_HELP.get(v, v) for k, v in descriptions.items()
        }
        hooks.append((server, 'BROWSE_FIELD_DESCRIPTIONS', descriptions, server.BROWSE_FIELD_DESCRIPTIONS))
    # 作者排序說明可能已在外掛啟動前存入類別。
    author_sort = getattr(sys.modules.get('calibre.gui2.metadata.basic_widgets'), 'AuthorSortEdit', None)
    tooltip = getattr(author_sort, 'TOOLTIP', None)
    if tooltip in OFFICIAL:
        author_sort.TOOLTIP = OFFICIAL[tooltip]
        hooks.append((author_sort, 'TOOLTIP', tooltip, author_sort.TOOLTIP))
    for name in ('_', 'ngettext', 'pgettext'):
        for owner in (builtins, localization):
            original = getattr(owner, name, None)
            if original is None:
                continue
            wrapper = native_pgettext(original) if name == 'pgettext' else native_gettext(original, editor)
            setattr(owner, name, wrapper)
            hooks.append((owner, name, original, wrapper))
            replace_imports(name, original, wrapper)
    return hooks


def restore_native_text(hooks):
    # 包含啟動後才匯入並保留翻譯函式的模組。
    for owner, name, original, wrapper in reversed(hooks):
        if name in ('_', 'ngettext', 'pgettext'):
            replace_imports(name, wrapper, original)
        if getattr(owner, name, None) is wrapper:
            setattr(owner, name, original)
