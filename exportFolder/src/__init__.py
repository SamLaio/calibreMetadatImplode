from calibre_plugins.export_folder.i18n import _ as tr
from calibre.customize import InterfaceActionBase

__license__ = 'GPL v3'


class ExportFolder(InterfaceActionBase):
    name = 'Export Folder'
    description = tr('Export selected library books to a preset folder from the context menu.')
    author = 'SamLiao & Codex'
    version = (1, 2, 3)
    minimum_calibre_version = (9, 18, 0)
    supported_platforms = ['windows']
    actual_plugin = 'calibre_plugins.export_folder.ui:ExportFolderAction'
