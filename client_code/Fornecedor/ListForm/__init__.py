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
from ...utils.exceptions import NotAuthorisedException, NotLoggedInException
from ...utils import consts


@routing.route(consts.fornecedor_list, title=f"{consts.fornecedor_plural} | {consts.app_name}")
class ListForm(ListFormTemplate):
    def __init__(self, **properties):
        self.get_data()
        self.init_components(**properties)

    def get_data(self):
        self.items = []
        try:
            self.items = anvil.server.call('get_client_fornecedores').search()
        except (NotAuthorisedException, NotLoggedInException) as e:
            print(e)
            Notification(str(e), style="danger").show()
            routing.go_back()
            
    def form_show(self, **event_args):
        self.repeating_panel_1.items = self.items
        
    def btn_add_fornecedor_click(self, **event_args):
        routing.set_url_hash(f"{consts.fornecedor_edit}?id=", load_from_cache=False)
        routing.remove_from_cache(f"{consts.fornecedor_edit}?id=")
