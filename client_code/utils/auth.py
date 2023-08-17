import anvil.users
import anvil.server
from .exceptions import NotAuthorisedException, NotLoggedInException


def check_user_authorisation(operation = None):
    user = anvil.users.get_user()
    if not user:
        raise NotLoggedInException()
    ## TODO: implement authorization
    if user['codigo_perfil'] != '1':
        raise NotAuthorisedException()
