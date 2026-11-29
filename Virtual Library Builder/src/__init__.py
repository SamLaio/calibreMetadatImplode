from calibre_plugins.virtual_library_builder.i18n import _ as tr
from calibre.customize import InterfaceActionBase

__license__ = 'GPL v3'


class VirtualLibraryBuilder(InterfaceActionBase):
    name = 'Virtual Library Builder'
    description = tr('Create and edit native calibre virtual libraries.')
    author = 'SamLiao & Codex'
    version = (0, 1, 19)
    minimum_calibre_version = (9, 19, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    actual_plugin = 'calibre_plugins.virtual_library_builder.ui:BuilderAction'
