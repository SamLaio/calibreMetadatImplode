from calibre.gui2.actions import InterfaceAction
from calibre_plugins.custom_column_layout import layout
from calibre_plugins.custom_column_layout.i18n import _ as tr


class CustomColumnLayoutAction(InterfaceAction):
    name = 'Custom Column Layout'
    action_spec = (tr('Custom Column Layout'), None, None, None)
    action_type = 'global'
    dont_add_to = InterfaceAction.all_locations

    def genesis(self):
        self.qaction.setVisible(False)

    def initialization_complete(self):
        layout.install(self.interface_action_base_plugin.do_user_config)

    def shutting_down(self):
        layout.uninstall()
        return True
