from ._anvil_designer import RowTemplate1Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import augment, routing
from ....utils import consts

    
class RowTemplate1(RowTemplate1Template):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)
        augment.set_event_handler(self, 'click', self.row_click)

    def row_click(self, **event_args):
        routing.set_url_hash(f"{consts.produto_edit}?codigo={self.item['CodigoProduto']}", load_from_cache=False)
