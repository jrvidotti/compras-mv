import anvil.users
import anvil.server
from .exceptions import NotAuthorisedException, NotLoggedInException


def check_user_authorisation(role=None):
    print('check_user_authorisation')
    print(f'role: {role}')
    user = anvil.users.get_user()
    if not user:
        raise NotLoggedInException()
    ## TODO: implement authorization
    if user["codigo_perfil"] not in ["1", "17", "24", "2029"]:
        raise NotAuthorisedException(
            f'Grupo do usuário ({user["codigo_perfil"]}) deve ser: COMPRAS, COMPRAS CADASTRO, CALIBER ou SUPERADMIN'
        )
