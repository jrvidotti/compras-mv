from ._anvil_designer import PreCadastroFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import routing

from ...Globals import consts

@routing.route(consts.produto_pre, title=f"Pré-cadastro de {consts.produto_plural} | {consts.app_name}")
class PreCadastroForm(PreCadastroFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        self.tabulator.data = [{}, {}, {}]
        self.tabulator.columns = [
            {"title":"Name", "field":"name", "width":150},
    	 	{"title":"Age", "field":"age", "hoz_align":"left", "formatter":"progress"},
    	 	{"title":"Favourite Color", "field":"col"},
    	 	{"title":"Date Of Birth", "field":"dob", "sorter":"date", "hoz_align":"center"},
        ]

    def form_show(self, **event_args):
        """This method is called when the column panel is shown on the screen"""
        pass
        