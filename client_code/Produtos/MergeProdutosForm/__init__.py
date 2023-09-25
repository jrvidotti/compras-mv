from ._anvil_designer import MergeProdutosFormTemplate
from anvil import *
import anvil.server
import anvil.users
import anvil.tables as tables
from anvil_extras import routing
from anvil.js.window import navigator
from anvil_extras.storage import local_storage
import webbrowser

from ...Globals import consts


@routing.route(
    consts.produto_merge, title=f"Mesclagem de {consts.produto_plural} | {consts.app_name}", full_width_row=True
)
class MergeProdutosForm(MergeProdutosFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        # Any code you write here will run before the form opens.

    def btn_merge_click(self, **event_args):
        anvil.server.call("tagone_merge_produtos", 
                          int(self.inp_codigo_origem.text), 
                          int(self.inp_codigo_destino.text))
        self.get_tasks()

    def get_tasks(self):
        tasks_merge_produto = anvil.server.call("get_client_tasks_merge_produto")
        self.repeating_panel_1.items = tasks_merge_produto.search(tables.order_by("data_criacao", ascending=False))

    def btn_refresh_click(self, **event_args):
        self.get_tasks()

        
