import anvil.secrets
import anvil.users
import anvil.tables as tables
from anvil.tables import app_tables
import anvil.server


@anvil.server.callable
def get_user_pedidos_info():
    pedidos_info = app_tables.pedido_info.search(
        tables.order_by("data_criacao", ascending=False), user=anvil.users.get_user()
    )
    return pedidos_info

