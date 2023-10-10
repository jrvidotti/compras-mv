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

from ....Globals import consts
from tabulator.Tabulator import row_selection_column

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

        def row_selection_changed(selected):
            def innerfn(row):
                data = row.get_data()
                print(f'row_selection_changed {selected} {data["id"]}')
                table_row = row.get_table_row()
                new_roles = [*(self.item['roles'] or [])]
                roles_ids = [r.get_id() for r in new_roles] 
                if selected:
                    if data['id'] not in roles_ids:
                        new_roles = [*new_roles, table_row]
                else:
                    new_roles = [r for r in new_roles if r.get_id() != data['id']]
                self.item['roles'] = new_roles
            return innerfn

        self.tab_roles.on('rowSelected', row_selection_changed(True))
        self.tab_roles.on('rowDeselected', row_selection_changed(False))

        def select_roles(data):
            self.tab_roles.deselect_row()
            roles_ids = [r.get_id() for r in self.item['roles'] or []] 
            self.tab_roles.select_row(roles_ids)
        
        self.tab_roles.on('dataProcessed', select_roles)


    def form_show(self, **event_args):
        pass

