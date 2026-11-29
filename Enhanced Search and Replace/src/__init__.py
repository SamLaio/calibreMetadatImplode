from calibre_plugins.text_regex_p0.i18n import _ as tr
from calibre.customize import EditBookToolPlugin

class TextRegexP0Plugin(EditBookToolPlugin):
    name = 'Enhanced Search and Replace'
    description = tr('Search text files throughout the book with regex group previews, navigation and selected replacements')
    supported_platforms = ['windows', 'osx', 'linux']
    author = 'SamLiao & Codex'
    version = (1, 2, 1)
    minimum_calibre_version = (9, 0, 0)
