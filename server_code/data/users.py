import anvil.secrets
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server

try:
    from apps.ComprasMV.client_code.Globals.auth import check_user_authorisation
except:
    from ..Globals.auth import check_user_authorisation


@anvil.server.callable
def get_client_users():
    check_user_authorisation("users.manage")
    return app_tables.users.client_writable()

@anvil.server.callable
def get_client_roles():
    check_user_authorisation("users.manage")
    return app_tables.roles.client_readable()
