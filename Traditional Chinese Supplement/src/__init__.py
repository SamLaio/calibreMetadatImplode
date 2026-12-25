from calibre.customize import EditBookToolPlugin, InterfaceActionBase

__license__ = 'GPL v3'


class TraditionalChineseSupplement(InterfaceActionBase, EditBookToolPlugin):
    name = 'Traditional Chinese Supplement'
    description = '以臺灣慣用的正體中文補譯與修訂 calibre 介面、修整報告及部分第三方外掛文字。'
    author = 'SamLiao & Codex'
    version = (1, 3, 1)
    minimum_calibre_version = (9, 17, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    actual_plugin = 'calibre_plugins.traditional_chinese_supplement.ui:TranslationAction'
    homepage = 'https://github.com/SamLaio/calibreMetadatImplode/tree/main/Traditional%20Chinese%20Supplement'
