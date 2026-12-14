import builtins
import sys

from calibre.utils import localization
from calibre_plugins.traditional_chinese_supplement.official import OFFICIAL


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


def native_gettext(original):
    def translate(text, *args):
        value = original(text, *args)
        if value not in OFFICIAL and (text, value) not in BY_SOURCE:
            return value
        module = sys._getframe(1).f_globals.get('__name__', '')
        if not module.startswith('calibre.gui2.'):
            return value
        return BY_SOURCE.get((text, value), OFFICIAL.get(value, value))
    return translate


def install_native_text():
    # Translate format strings before calibre supplies filenames, counts and titles.
    hooks = []
    for name in ('_', 'ngettext'):
        for owner in (builtins, localization):
            original = getattr(owner, name)
            wrapper = native_gettext(original)
            setattr(owner, name, wrapper)
            hooks.append((owner, name, original, wrapper))
            for module_name, module in tuple(sys.modules.items()):
                if module_name.startswith('calibre.gui2.') and module is not None and vars(module).get(name) is original:
                    setattr(module, name, wrapper)
    return hooks


def restore_native_text(hooks):
    # Include GUI modules imported after startup that cached the wrapper.
    for owner, name, original, wrapper in reversed(hooks):
        for module_name, module in tuple(sys.modules.items()):
            if module_name.startswith('calibre.gui2.') and module is not None and vars(module).get(name) is wrapper:
                setattr(module, name, original)
        if getattr(owner, name, None) is wrapper:
            setattr(owner, name, original)
