from ._anvil_designer import ListFormTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from anvil_extras import routing

@routing.route('fornecedores', title="Fornecedores | Compras MV")
class ListForm(ListFormTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)

    def form_show(self, **event_args):
        self.repeating_panel_1.items = anvil.server.call('get_client_fornecedores').search()

    def btn_add_fornecedor_click(self, **event_args):
        routing.set_url_hash("fornecedor?id=", load_from_cache=False)
        routing.remove_from_cache("fornecedor?id=")
