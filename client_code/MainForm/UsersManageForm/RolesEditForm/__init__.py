from ._anvil_designer import RolesEditFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RolesEditForm(RolesEditFormTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)
        print(properties)
        
        row_selection_column = {
            "formatter": "rowSelection",
            "title_formatter": "rowSelection",
            "title_formatter_params": {"rowRange": "visible"},
            "width": 40,
            "hoz_align": "center",
            "header_hoz_align": "center",
            "header_sort": False,
            "cell_click": lambda e, cell: cell.getRow().toggleSelect(),
        }
        self.tabulator.columns = [
            row_selection_column,
            {"title": "Permissão", "field": "description"},
        ]
        self.tabulator.options = {
            "app_table": app_tables.roles,
        }