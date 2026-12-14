"""Derived from SaumeZipToCbz 1.0.0 by Saume, modified 2026-12-14.
https://www.mobileread.com/forums/showthread.php?t=309478
"""
from calibre.customize import FileTypePlugin

__license__ = 'GPL v3'
__copyright__ = '2018, Saume'

FORMATS = {'ZIP': 'CBZ', 'RAR': 'CBR'}


def _(message):
    return message


try:
    load_translations()
except NameError:
    pass


class SaumeZipToCbz(FileTypePlugin):
    name = 'ZIP-RAR to Comic Book'
    description = _('Keep ZIP and RAR originals and add CBZ and CBR formats for the current book.')
    author = 'Saume, SamLiao & Codex'
    version = (1, 0, 0, 2)
    minimum_calibre_version = (9, 19, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    can_be_disabled = True
    file_types = set(fmt.lower() for fmt in FORMATS)
    on_postimport = True
    on_postconvert = True
    priority = 1

    def postadd(self, book_id, fmt_map, db):
        for fmt in fmt_map:
            self.postimport(book_id, fmt, db)

    def postimport(self, book_id, book_format, db):
        source = book_format.upper()
        target = FORMATS.get(source)
        if not target:
            return
        api = getattr(db, 'new_api', db)
        if api.has_format(book_id, target):
            return
        path = api.format_abspath(book_id, source)
        if path:
            api.add_format(book_id, target, path, replace=False, run_hooks=False)

    postconvert = postimport
