from ._anvil_designer import TestFormTemplate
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


@routing.route(
    consts.run_tests,
    title=f"Testes de sistema | {consts.app_name}",
    full_width_row=True,
)
class TestForm(TestFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        # Any code you write here will run before the form opens.

    def button_1_click(self, **event_args):
        """This method is called when the button is clicked"""
        with Notification("Unit tests running..."):
            anvil.server.call("run_tests")
