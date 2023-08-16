import anvil.users
import anvil.server


class NotLoggedInException(anvil.server.AnvilWrappedError):
    def __init__(self, message = "Usuário precisa fazer login"):
        super().__init__(message)
anvil.server._register_exception_type('auth.NotLoggedInException', NotLoggedInException)


class NotAuthorisedException(anvil.server.AnvilWrappedError):
    def __init__(self, message = "Usuário não autorizado"):
        super().__init__(message)
anvil.server._register_exception_type('auth.NotAuthorisedException', NotAuthorisedException)


def check_user_authorisation(operation = None):
    user = anvil.users.get_user()
    if not user:
        raise NotLoggedInException()
    ## TODO: implement authorization
    if user['codigo_perfil'] != '1':
        raise NotAuthorisedException()
