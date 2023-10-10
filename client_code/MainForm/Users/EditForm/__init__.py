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
        self.roles = [{
            'id': r.get_id(), 
            'description': r['description'],
        } for r in list(self.roles_client.search())]
        self.item = self.users_client.get_by_id(self.user_id)
        self.init_components(**properties)
        self.check_is_admin.checked = self.item['is_admin']
        self.flow_panel_1.add_component(Spacer(), index=2, expand=True)
        self.format_tab_roles()

    def format_tab_roles(self):
        self.tab_roles.columns = [
            row_selection_column,
            {'title': 'Permissão', 'field': 'description'},
        ]
        
        self.tab_roles.options = {
            'data': self.roles,
            'progressive_load': 'load',
            'pagination': False,
            # 'auto_columns': True,
        }

        def select_roles():
            try:
                self.tab_roles.deselect_row()
                roles_ids = [r.get_id() for r in self.item['roles'] or []] 
                self.tab_roles.select_row(roles_ids)
            except:
                print('select_roles exception')

        self.tab_roles.on('dataProcessed', lambda data: select_roles())
        self.tab_roles.on('tableBuilt', lambda: select_roles())


    def form_show(self, **event_args):
        pass

    def btn_gravar_click(self, **event_args):
        table_rows = self.tab_roles.get_data()
        selected = [r['id'] for r in self.tab_roles.get_selected_data()]
        # [r for r in table_rows in r.get_id() in selected]
        self.item.update(
            is_admin=self.check_is_admin.checked,
            roles=selected,
        )

    def btn_back_click(self, **event_args):
        routing.go_back()





