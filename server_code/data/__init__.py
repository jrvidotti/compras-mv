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


@anvil.server.callable
def init_db():
    from ..auth import roles
    
    for r in roles:
        roles = app_tables.roles.search(name=r)
        if not len(roles):
            desc = ' - '.join(r.split('.')).replace('_', ' ')
            app_tables.roles.add_row(name=r, description=desc)
