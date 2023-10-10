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
    return app_tables.users.client_readable()

@anvil.server.callable
def get_client_roles():
    check_user_authorisation("users.manage")
    return app_tables.roles.client_readable()


@anvil.server.callable
def update_user(username, is_admin, roles_ids):
    check_user_authorisation("users.write")
    
    row = app_tables.users.get(username=username)
    if not row:
        raise Exception(f"Fornecedor não encontrado! ID {id}")

    roles = [app_tables.roles.get_by_id(id) for id in roles_ids]
    
    row.update(
        is_admin=is_admin,
        roles=roles,
    )
