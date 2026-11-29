from calibre_plugins.tag_cloud.i18n import _ as tr
from calibre.customize import InterfaceActionBase

__license__ = 'GPL v3'


class TagCloud(InterfaceActionBase):
    name = 'Tag Cloud'
    description = tr('Show a metadata cloud in the sidebar or a floating window, with field selection, filtering and metadata editing.')
    author = 'SamLiao & Codex'
    version = (0, 1, 8)
    minimum_calibre_version = (9, 19, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    actual_plugin = 'calibre_plugins.tag_cloud.ui:TagCloudAction'

    def is_customizable(self):
        return True

    def do_user_config(self, parent=None):
        action = getattr(self, 'actual_plugin_', None)
        if action is not None and action.panel is not None:
            action.panel.configure()
        else:
            from calibre.gui2 import info_dialog
            info_dialog(parent, 'Tag Cloud', tr('Restart calibre before opening Tag Cloud settings.'), show=True)
