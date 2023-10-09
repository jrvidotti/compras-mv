from ._anvil_designer import EditFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

try:
    from apps.AnvilExtras.client_code import routing
except:
    from anvil_extras import routing

from tabulator.Tabulator import row_selection_column
from ....Globals import consts

@routing.route(consts.user_edit, url_keys=["id", routing.ANY], title=f"{consts.user} | {consts.app_name}")
class EditForm(EditFormTemplate):
    def __init__(self, **properties):
        self.changed = False
        self.user_id = self.url_dict["id"]
        self.users_client = anvil.server.call('get_client_users')
        self.roles_client = anvil.server.call('get_client_roles')
        self.item = self.users_client.get_by_id(self.user_id)
        self.init_components(**properties)
        self.format_tab_roles()
        # self.label_title = f"Editar usuário {self.item['nome']}"
        # self.check_is_admin.checked = self.item['is_admin']

    def format_tab_roles(self):
        self.tab_roles.columns = [
            row_selection_column,
            {'title': 'Permissão', 'field': 'description'},
        ]
        
        self.tab_roles.options = {
            'app_table': self.roles_client,
            'progressive_load': 'load',
            'pagination': False,
            # 'auto_columns': True,
        }