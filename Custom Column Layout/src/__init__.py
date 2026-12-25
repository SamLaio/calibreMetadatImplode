from calibre.customize import InterfaceActionBase
from calibre_plugins.custom_column_layout.i18n import _ as tr

__license__ = 'GPL v3'


class CustomColumnLayout(InterfaceActionBase):
    name = 'Custom Column Layout'
    description = tr('Reorder custom columns and choose which names appear above their input fields when editing metadata.')
    author = 'SamLiao & Codex'
    version = (0, 1)
    minimum_calibre_version = (9, 21, 0)
    supported_platforms = ['windows', 'osx', 'linux']
    actual_plugin = 'calibre_plugins.custom_column_layout.ui:CustomColumnLayoutAction'
    homepage = 'https://github.com/SamLaio/calibreMetadatImplode/tree/main/Custom%20Column%20Layout'

    def is_customizable(self):
        return True

    def config_widget(self):
        from .settings import ConfigWidget
        return ConfigWidget(self.actual_plugin_.gui.current_db)

    def save_settings(self, widget):
        widget.save_settings()
