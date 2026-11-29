from calibre_plugins.toolbar_manager.i18n import _ as tr
from calibre.customize import InterfaceActionBase

__license__ = 'GPL v3'


class ToolbarManager(InterfaceActionBase):
    name = 'Toolbar Manager'
    description = tr('Move or remove toolbar buttons with right-click, and open plugin homepages, options and toolbar settings.')
    author = 'SamLiao & Codex'
    version = (1, 0, 1)
    minimum_calibre_version = (9, 17, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    actual_plugin = 'calibre_plugins.toolbar_manager.ui:ToolbarManagerAction'
    homepage = 'https://github.com/SamLaio/calibreMetadatImplode/tree/main/Toolbar%20Manager'
