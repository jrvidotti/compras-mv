from ._anvil_designer import ItemTemplate1Template
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from anvil_extras import routing
from ....Globals import consts


class ItemTemplate1(ItemTemplate1Template):
    def __init__(self, **properties):
        self.init_components(**properties)

    def title_link_click(self, **event_args):
        routing.set_url_hash(
            f"{consts.fornecedor_edit}?id={self.item.get_id()}", load_from_cache=False
        )
