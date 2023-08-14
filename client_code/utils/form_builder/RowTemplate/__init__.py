from ._anvil_designer import RowTemplateTemplate
from anvil import *
import anvil.server

class RowTemplate(RowTemplateTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)
        print(self.content)