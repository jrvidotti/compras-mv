import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
from ..utils import consts
from ..tagone import TagoneClient
from ..utils import auth 

@anvil.server.callable
def get_user_pedidos_info():
    pedidos_info = app_tables.pedido_info.search(
        tables.order_by("data_criacao", ascending=False),
        user=anvil.users.get_user()
    )
    return pedidos_info



