from ._anvil_designer import UsersManageFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from ...Globals import consts

try:
    from apps.AnvilExtras.client_code import routing
except:
    from anvil_extras import routing


@routing.route(consts.users_manage, title=f"Gerenciar usuários | {consts.app_name}", full_width_row=True)
class UsersManageForm(UsersManageFormTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)
        #
