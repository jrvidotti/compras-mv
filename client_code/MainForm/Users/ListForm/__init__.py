from ._anvil_designer import ListFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import json
from ....Globals import consts

try:
    from apps.AnvilExtras.client_code import routing
except:
    from anvil_extras import routing

from tabulator.Tabulator import row_selection_column


@routing.route(consts.user_list, title=f"Gerenciar {consts.user_plural} | {consts.app_name}", full_width_row=True)
class ListForm(ListFormTemplate):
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
        edit_icon = lambda cell: '<svg xmlns="http://www.w3.org/2000/svg" height="1em" viewBox="0 0 576 512"><!--! Font Awesome Free 6.4.2 by @fontawesome - https://fontawesome.com License - https://fontawesome.com/license (Commercial License) Copyright 2023 Fonticons, Inc. --><path d="M402.6 83.2l90.2 90.2c3.8 3.8 3.8 10 0 13.8L274.4 405.6l-92.8 10.3c-12.4 1.4-22.9-9.1-21.5-21.5l10.3-92.8L388.8 83.2c3.8-3.8 10-3.8 13.8 0zm162-22.9l-48.8-48.8c-15.2-15.2-39.9-15.2-55.2 0l-35.4 35.4c-3.8 3.8-3.8 10 0 13.8l90.2 90.2c3.8 3.8 10 3.8 13.8 0l35.4-35.4c15.2-15.3 15.2-40 0-55.2zM384 346.2V448H64V128h229.8c3.2 0 6.2-1.3 8.5-3.5l40-40c7.6-7.6 2.2-20.5-8.5-20.5H48C21.5 64 0 85.5 0 112v352c0 26.5 21.5 48 48 48h352c26.5 0 48-21.5 48-48V306.2c0-10.7-12.9-16-20.5-8.5l-40 40c-2.2 2.3-3.5 5.3-3.5 8.5z"/></svg>'
        def edit_click(e, cell):
            print(cell.get_data())
        
        self.tabulator.columns = [
            {'formatter': edit_icon, 'width': 40, 'hoz_align': "center", 'cell_click': edit_click},
            {"title": "Usuário", "field": "username", "minWidth": 200, "editor": False, "vertAlign": "middle"},
            {"title": "Admin", "field": "is_admin", "formatter": "tickCross","hoz_align": "center", "header_hoz_align": "center"},
            {"title": "Permissões", "field": "roles", "formatter": fmt_roles, "hoz_align": "center", "header_hoz_align": "center"},
        ]

        def row_click(e, row):
            pass
            # self.panel_edit.visible = True
            # table_row = row.get_table_row()
            # self.tabulator.deselect_row() 
            # row.toggle_select()
            # roles = [r.get_id() for r in table_row['roles'] or []]
            # self.tab_roles.deselect_row()
            # self.tab_roles.select_row(roles)

        self.tabulator.options = {
            "app_table": self.users_client,
            'progressive_load': 'load',
            'pagination': False,
        }
        
        self.tabulator.on("row_click", row_click)


