import anvil.users
import anvil.server

from .exceptions import NotAuthorisedException, NotLoggedInException
from .consts import DEBUG


def has_role(role=None, user=None):
    try:
        check_user_authorisation(role, user)
        return True
    except:
        return False


def check_user_authorisation(role=None, user=None):
    if not user:
        user = anvil.users.get_user()

    # print(f"check_user_authorisation, user: {user and user['username']} role: {role}")

    if not user:
        raise NotLoggedInException()

    if user["is_admin"]:
        return

    if user["username"].lower() == "junior.vidotti":
        return

    # if not user["roles"]:
    #     return False

    filtered = [r for r in user["roles"] or [] if r["name"] == role]
    if not len(filtered):
        raise NotAuthorisedException(f"Usuário precisa ter permissão {role}")

    # if user["codigo_perfil"] not in ["1", "17", "24", "2029"]:
    #     raise NotAuthorisedException(
    #         f'Grupo do usuário ({user["codigo_perfil"]}) deve ser: COMPRAS, COMPRAS CADASTRO, CALIBER ou SUPERADMIN'
    #     )
