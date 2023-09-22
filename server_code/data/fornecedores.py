import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server

try:
    from apps.ComprasMV.client_code.Globals.auth import check_user_authorisation
    from apps.ComprasMV.client_code.Globals.exceptions import (
        NotFoundException,
        NotAuthorisedException,
        NotLoggedInException,
    )
except:
    from ..Globals.auth import check_user_authorisation
    from ..Globals.exceptions import (
        NotFoundException,
        NotAuthorisedException,
        NotLoggedInException,
    )


@anvil.server.callable
def get_client_fornecedores():
    check_user_authorisation("fornecedores.read")
    return app_tables.fornecedores.client_readable()


@anvil.server.callable
def get_fornecedor_by_id(id):
    check_user_authorisation("fornecedores.read")
    item = app_tables.fornecedores.get_by_id(id)
    if not item:
        raise NotFoundException()
    return item


@anvil.server.callable
def upsert_fornecedor(item, id):
    check_user_authorisation("fornecedores.upsert")
    if id:
        row = app_tables.fornecedores.get_by_id(id)
        if not row:
            raise Exception(f"Fornecedor não encontrado! ID {id}")
        row.update(**item)
    else:
        row = app_tables.fornecedores.add_row(**item)
    return row
