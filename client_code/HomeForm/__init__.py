from ._anvil_designer import HomeFormTemplate
from anvil import *

from anvil_extras import routing

@routing.route('home', title='Compras MV')  #multiple decorators allowed
@routing.route('',     title='Compras MV')
class HomeForm(HomeFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        # Any code you write here will run before the form opens.
