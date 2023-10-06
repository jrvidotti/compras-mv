from ._anvil_designer import UsersManageFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

@routing.route(
    consts.run_tests, title=f"Testes de sistema | {consts.app_name}", full_width_row=True
)
class UsersManageForm(UsersManageFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        # Any code you write here will run before the form opens.
