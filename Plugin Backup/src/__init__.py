from calibre_plugins.plugin_backup.i18n import _ as tr
from calibre.customize import InterfaceActionBase

__license__ = 'GPL v3'


class PluginBackup(InterfaceActionBase):
    name = 'Plugin Backup'
    description = tr('Back up or restore third-party plugins and their enabled states in bulk, optionally including settings.')
    author = 'SamLiao & Codex'
    version = (0, 1, 1)
    minimum_calibre_version = (9, 19, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    actual_plugin = 'calibre_plugins.plugin_backup.ui:PluginBackupAction'
