from ._anvil_designer import ListFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
import anvil.users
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
        self.repeating_panel_1.items = anvil.server.call("get_user_pedidos_info")
