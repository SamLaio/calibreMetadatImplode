from calibre_plugins.cbz_output.i18n import _ as tr
from calibre.customize.conversion import OutputFormatPlugin

__license__ = 'GPL v3'
__copyright__ = '2026, SamLiao & Codex'


class CBZOutput(OutputFormatPlugin):
    name = 'CBZ Output'
    description = tr('Export book images in reading order to a CBZ archive with unique filenames.')
    author = 'SamLiao & Codex'
    version = (0, 1, 1)
    minimum_calibre_version = (9, 19, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    file_type = 'cbz'

    def convert(self, oeb_book, output_path, input_plugin, opts, log):
        from calibre_plugins.cbz_output.core import ordered_images, write_cbz

        pages = ordered_images(oeb_book, log)
        write_cbz(output_path, pages)
        log.info(tr('Exported {value0} image pages to CBZ.').format(value0=len(pages)))
