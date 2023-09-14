from unittest import TestCase

# Server is required for the uplink connection
import anvil.server

# This import allows the decorated server callable to run on the uplink.
# Without it, they will run inside the app.
# With this import the server callable will run in a thread different from the
# test. Set a breakpoint on the server callable function to debug.

# import server_code.ServerModule

# Different statements to import Globals when running on uplink vs on server.
# Importing Globals will instantiate the global variable that will contain all
# the data used on the client.
# For this example let's make "boxes" that global variable.

if anvil.server.context.type == "uplink":
    anvil.server.connect(r"MrmOiVjHdoo3Lg3CY1DCQ", url="ws://localhost:3032/_/uplink")

    # The user service can be useful to sign in and find database rows linked
    # to the current user.
    import anvil.users

    # The tables can be used to check test results or to get the user row.
    from anvil.tables import app_tables

    # running tests on pc
    from client_code.Globals import *

    anvil.users.force_login(app_tables.users.get(email="junior@modaverao.com.br"))
else:
    # running on Anvil server
    from .Globals import *


class TestsFornecedor(TestCase):
    def setUp(self) -> None:
        self.dados = AttributeDict(
            {
                "nome": "Fornecedor 1",
                "cnpj": "54.812.806/0001-03",
            }
        )

    def test_add(self):
        # test functionalities that don't need to save or read from database
        fornecedor1 = fornecedores.add_fornecedor(**self.dados)
        # candy1 = fornecedor1.add_candy('red', 'round')
        # candy2 = fornecedor1.add_candy('red', 'square')
        self.assertEqual(fornecedor1.nome, self.dados.nome)
        self.assertEqual(fornecedor1.nome_cnpj, f"{self.dados.nome} - {self.dados.cnpj}")

    def test_2(self):
        # test interactions with the database
        fornecedor1 = fornecedores.add_fornecedor(**self.dados)
        fornecedores.save()

        fornecedores2 = Fornecedores()
        fornecedores2.load()
        print(fornecedores2)
        # fornecedor1 = fornecedores2["box 1"]
