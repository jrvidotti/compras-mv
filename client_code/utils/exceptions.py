import anvil.users
import anvil.server


class NotFoundException(anvil.server.AnvilWrappedError):
    def __init__(self, message = "Registro não encontrado"):
        super().__init__(message)
anvil.server._register_exception_type('auth.NotFoundException', NotFoundException)

