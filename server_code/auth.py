import anvil.secrets
from tables import app_tables
import anvil.users
import anvil.server
from datetime import datetime
import os

try:
    from apps.ComprasMV.server_code.tagone import TagoneClient
    from apps.ComprasMV.client_code.Globals import consts
    from apps.ComprasMV.client_code.Globals.exceptions import AuthenticationFailed
except:
    from .tagone import TagoneClient
    from .Globals import consts
    from .Globals.exceptions import AuthenticationFailed


roles = [
    'fornecedores.read',
    'fornecedores.write',
    'produtos.read',
    'produtos.write',
    'produtos.merge',
    'arquivo_pedido.read',
    'arquivo_pedido.import',
    'arquivo_pedido.export',
    'cache.update',
    'tests.run',
    'users.read',
    'users.write',
]

@anvil.server.callable
def do_login_with_tagone(username, password):
    """
    Faz login com TagOne
    Se usuário não existe, é incluído ao fazer login.
    """
    try:
        if consts.DEBUG and username == "" and password == "":
            username = anvil.secrets.get_secret("TEST_USER")
            password = anvil.secrets.get_secret("TEST_PASSWORD")
    except:
        pass

    print('do_login_with_tagone called with username="{}"'.format(username))
    client = TagoneClient(False)
    try:
        user_data = client.do_login(username, password)
    except Exception as e:
        raise AuthenticationFailed("Erro ao fazer login no TagOne: {}".format(e))
    return authenticate_user_with_tagone(user_data=user_data, tagone_cookie=client.get_cookie())


def authenticate_user_with_tagone(user_data, tagone_cookie):
    # DEBUG
    print("tagone_cookie:", tagone_cookie)
    
    encrypted_cookie = anvil.secrets.encrypt_with_key("COOKIE_KEY", tagone_cookie)
    user = app_tables.users.get(username=user_data["username"])
    if user is None:
        user = app_tables.users.add_row(
            **user_data,
            tagone_cookie=encrypted_cookie,
            signed_up=datetime.now(),
            enabled=True,
        )
    else:
        user.update(
            **user_data,
            tagone_cookie=encrypted_cookie,
        )
    anvil.users.force_login(user, remember=True)
    return user


@anvil.server.callable
def do_logout():
    user = anvil.users.get_user()
    print("do_logout called with user={}".format(user["username"] if user else "None"))
    if user:
        user["tagone_cookie"] = None
        anvil.users.logout()


@anvil.server.callable
def get_active_user():
    return anvil.users.get_user()
