from calibre_plugins.skip_ascii_text.i18n import _ as tr
from calibre.gui2.actions import InterfaceAction
from calibre_plugins.skip_ascii_text.config import prefs
from calibre_plugins.skip_ascii_text.main import set_enabled
from calibre_plugins.skip_ascii_text.icons import create_icon


class SkipASCIITextPlugin(InterfaceAction):
    name = 'Skip ASCII Text Plugin'
    action_spec = (tr('Preserve original characters'), None, tr('Configure original filename character preservation'), None)

    def genesis(self):
        self.qaction.setIcon(create_icon())
        self.qaction.triggered.connect(self.configure)

    def initialization_complete(self):
        self.apply_settings()

    def configure(self):
        self.interface_action_base_plugin.do_user_config(parent=self.gui)

    def apply_settings(self):
        set_enabled(prefs['SKIP_ASCII_TEXT'])
        state = tr('Enabled') if prefs['SKIP_ASCII_TEXT'] else tr('Disabled')
        self.qaction.setToolTip(tr('Preserve original characters: ') + state)
