import anvil.users
import anvil.server


class NotLoggedInException(anvil.server.AnvilWrappedError):
    def __init__(self, message="Usuário precisa fazer login"):
        super().__init__(message)


anvil.server._register_exception_type("auth.NotLoggedInException", NotLoggedInException)


class NotAuthorisedException(anvil.server.AnvilWrappedError):
    def __init__(self, message="Usuário não autorizado"):
        super().__init__(message)


anvil.server._register_exception_type(
    "auth.NotAuthorisedException", NotAuthorisedException
)


class AuthenticationFailed(anvil.server.AnvilWrappedError):
    def __init__(self, message="Autenticação falhou"):
        super().__init__(message)


anvil.server._register_exception_type("auth.AuthenticationFailed", AuthenticationFailed)


class NotFoundException(anvil.server.AnvilWrappedError):
    def __init__(self, message="Registro não encontrado"):
        super().__init__(message)


anvil.server._register_exception_type("auth.NotFoundException", NotFoundException)


class ApiException(anvil.server.AnvilWrappedError):
    def __init__(self, message="Erro desconhecido na API"):
        super().__init__(message)


anvil.server._register_exception_type("auth.ApiException", ApiException)


class ValidationException(anvil.server.AnvilWrappedError):
    def __init__(self, message="Erro de validação"):
        super().__init__(message)


anvil.server._register_exception_type("auth.ValidationException", ValidationException)
