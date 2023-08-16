import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server

@anvil.server.callable
def get_client_fornecedores():
    # if user_is_authorised():
    return app_tables.fornecedores.client_readable()
      
@anvil.server.callable
def upsert_fornecedor(item, id):
    # if user_is_authorised():
    if id:
        row = app_tables.fornecedores.get_by_id(id)
        if not row:
            raise Exception(f"Fornecedor não encontrado! ID {id}")
        row.update(**item)
    else:
        row = app_tables.fornecedores.add_row(**item)
    return row
        
      