from ._anvil_designer import UsersManageFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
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
        self.users_client = anvil.server.call('get_client_users')
        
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
            {"title": "Permissões", "field": "roles", "formatter": ftm_roles, "hoz_align": "center", "header_hoz_align": "center"},
        ]

        def row_click(e, row):
            alert(str(e))
            
        self.tabulator.options = {
            "app_table": self.users_client,
        }
        
        self.tabulator.on("rowClick", row_click)

    def format_tab_roles(self):
        self.all_roles = app_tables.roles.search()
        self.all_roles[0][]
        self.tabulator.columns = [
            row_selection_column,
            {'title': 'Permissão', 'field':'image', 'formatter': Image, 'formatter_params': get_image_params},
        ]        
        self.tabulator.columns = [
            {"title": "Usuário", "field": "username", "minWidth": 200, "editor": False, "vertAlign": "middle"},
            {"title": "Admin", "field": "is_admin", "formatter": "tickCross","hoz_align": "center", "header_hoz_align": "center"},
            {"title": "Permissões", "field": "roles", "formatter": ftm_roles, "hoz_align": "center", "header_hoz_align": "center"},
        ]

