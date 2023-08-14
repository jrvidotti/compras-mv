from ._anvil_designer import MainFormTemplate
from anvil import *
from anvil_extras import routing

from ..Fornecedor.ListForm import ListForm as FornecedorListForm
# from ..FornecedorForm import FornecedorForm
# from ..ErrorForm import ErrorForm
from ..HomeForm import HomeForm

@routing.main_router
class MainForm(MainFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)
        self.links = [self.link_fornecedores]
        self.link_home.tag.url_hash = "home"
        self.link_fornecedores.tag.url_hash = "fornecedores"

    def nav_link_click(self, **event_args):
        url_hash = event_args["sender"].tag.url_hash
        routing.set_url_hash(url_hash, load_from_cache=False)

    def btn_refresh_click(self, **event_args):
        routing.reload_page()

