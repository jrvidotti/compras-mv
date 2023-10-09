from ._anvil_designer import UsersManageFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import json
from ...Globals import consts

try:
    from apps.AnvilExtras.client_code import routing
except:
    from anvil_extras import routing

from tabulator.Tabulator import row_selection_column


@routing.route(consts.users_manage, title=f"Gerenciar usuários | {consts.app_name}", full_width_row=True)
class UsersManageForm(UsersManageFormTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)
        # self.all_roles = app_tables.roles.search()
        self.users_client = anvil.server.call('get_client_users')
        self.roles_client = anvil.server.call('get_client_roles')
        
        def toggle_admin(e, cell):
            data = cell.get_row().get_data()
            user = self.users_client.get_by_id(data['id'])
            new_value = not cell.get_value()
            user['is_admin'] = new_value
            cell.set_value(new_value)

        def edit_roles(e, cell):
            alert(
                content=RolesEditForm(),
                title="Editar permissões",
                large=False,
            )

        fmt_roles = lambda cell: f'{len(cell.get_value())}' if cell.get_value() else '0'
        
        self.tabulator.columns = [
            {"title": "Usuário", "field": "username", "minWidth": 200, "editor": False, "vertAlign": "middle"},
            {"title": "Admin", "field": "is_admin", "formatter": "tickCross","hoz_align": "center", "header_hoz_align": "center"},
            {"title": "Permissões", "field": "roles", "formatter": fmt_roles, "hoz_align": "center", "header_hoz_align": "center"},
        ]

        def row_click(e, row):
            self.panel_edit.visible = True
            print(row.get_data())
            table_row = row.get_table_row()
            self.tabulator.deselect_row() 
            # self.tabulator.select_row(table_row.get_id())
            row.toggle_select()
            print(table_row)
            print(self.tabulator.get_selected_rows())
            print(self.tabulator.get_selected_data())
            # roles = [r['name'] for r in row.get_data()['roles'] or []]
            # self.tab_roles.deselect_row()
            # indexes = [i + 1 for i, r in enumerate(self.tab_roles.data) if r['name'] in roles]
            # print(indexes)
            # print(self.tab_roles.get_row()())
            # for i in indexes:
            #     print(i)
            #     r = self.tab_roles.get_row(i)
            #     print(r)
            #     r.toggle_select()
            
        self.tabulator.options = {
            "app_table": self.users_client,
            'progressive_load': 'load',
            'pagination': False,
            "selectable": True,
        }
        
        self.tabulator.on("row_click", row_click)
        self.tabulator.deselect_row()         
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
        self.tab_roles.deselect_row() 

    def tab_roles_row_click(self, row, **event_args):
        """This method is called when a row is clicked"""
        pass

