from calibre_plugins.plugin_hub.i18n import _ as tr
from calibre.customize import PreferencesPlugin
from calibre.utils.localization import _


class PluginHub(PreferencesPlugin):
    name = 'Plugin Hub'
    description = tr('Manage plugins from calibre, GitHub and Gitea.')
    author = 'SamLiao & Codex'
    version = (0, 4, 10)
    minimum_calibre_version = (9, 19, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    category = 'Advanced'
    gui_category = _('Advanced')
    category_order = 5
    name_order = 6
    gui_name = tr('Plugin Hub')
    icon = 'plugins.png'
    config_widget = 'calibre_plugins.plugin_hub.preferences:ConfigWidget'

    def initialize(self):
        from pathlib import Path
        from calibre.utils.config import config_dir
        data = self.load_resources(['images/updater.svg'])['images/updater.svg']
        path = Path(config_dir) / 'plugins' / 'resources' / 'plugin_hub' / 'updater.svg'
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)
        self.icon = str(path)
        from .preferences_layout import install_layout
        install_layout()
