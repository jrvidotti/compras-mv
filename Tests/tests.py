from unittest import TestCase

# Server is required for the uplink connection
import anvil.server

# This import allows the decorated server callable to run on the uplink.
# Without it, they will run inside the app.
# With this import the server callable will run in a thread different from the
# test. Set a breakpoint on the server callable function to debug.

# import server_code.FornecedoresModule

# Different statements to import Globals when running on uplink vs on server.
# Importing Globals will instantiate the global variable that will contain all
# the data used on the client.
# For this example let's make "fornecedores" that global variable.
if anvil.server.context.type == "uplink":
    anvil.server.connect(r"MrmOiVjHdoo3Lg3CY1DCQ", url="ws://localhost:3033/_/uplink")

    # The user service can be useful to sign in and find database rows linked
    # to the current user.
    import anvil.users

    # The tables can be used to check test results or to get the user row.
    from anvil.tables import app_tables

    # running tests on pc
    from client_code.Globals import *
    from client_code.Globals.exceptions import ValidationException, NotFoundException

    anvil.users.force_login(app_tables.users.get(email="junior@modaverao.com.br"))
else:
    # running on Anvil server
    from .Globals import *
    from .Globals.exceptions import ValidationException, NotFoundException


cnpj_ok = "54.812.806/0001-03"
cnpj_errado = "11.111.111/1111-11"
dados = [
    AttributeDict(
        {
            "nome": "Fornecedor 1",
            "cnpj": cnpj_ok,
            "marcas": ["Marca 1", "Marca 2"],
        }
    ),
    AttributeDict(
        {
            "nome": "Fornecedor 2",
            "cnpj": "22.734.851/0001-09",
            "marcas": ["Marca 3"],
        }
    ),
]
anvil.server.call("do_login_with_tagone", username="", password="")


class TestsFornecedor(TestCase):
    def setUp(self) -> None:
        pass

    def test_add(self):
        # test functionalities that don't need to save or read from database
        fornecedor1 = Fornecedor(**dados[0])
        self.assertEqual(fornecedor1.nome, dados[0].nome)
        self.assertEqual(fornecedor1.to_dict(), dados[0])
        self.assertEqual(fornecedor1.nome_cnpj, f"{dados[0].nome} - {dados[0].cnpj}")

    def test_invalid_fornecedor(self):
        fornecedor = Fornecedor(nome="Fornecedor inválido 1", cnpj=cnpj_ok)
        self.assertRaises(ValidationException, fornecedor.save)

        fornecedor = Fornecedor(
            nome="Fornecedor inválido 2", cnpj=cnpj_errado, marcas=["Marca 1"]
        )
        self.assertRaises(ValidationException, fornecedor.save)

        fornecedor = Fornecedor(cnpj=cnpj_ok, marcas=["Marca 1"])
        self.assertRaises(ValidationException, fornecedor.save)

    def test_success(self):
        # test interactions with the database
        fornecedor = Fornecedor(**dados[0])
        fornecedor.save()
        self.assertIsNotNone(fornecedor.id)

        fornecedor2 = Fornecedor.get_by_id(fornecedor.id)
        self.assertDictEqual(fornecedor.to_dict(), fornecedor2.to_json())

        # test update
        fornecedor.nome = "Fornecedor 1 - atualizado"
        fornecedor.save()

        fornecedor2 = Fornecedor.get_by_id(fornecedor.id)
        self.assertDictEqual(fornecedor.to_dict(), fornecedor2.to_json())

        # test delete
        id = fornecedor.id
        fornecedor.delete()
        self.assertRaises(NotFoundException, Fornecedor.get_by_id, id)

    def test_bulk_upsert_load_ok(self):
        fornecedores = Fornecedores()
        fornecedores.delete_all()
        fornecedores.get = [Fornecedor(**fornecedor) for fornecedor in dados]
        fornecedores.save()
        self.assertEqual(len(fornecedores.get), len(dados))

        fornecedores.get[0].save()
        self.assertEqual(len(fornecedores.get), len(dados))

        fornecedores.get()
        self.assertEqual(len(fornecedores.get), len(dados))

        fornecedores.save()
        self.assertEqual(len(fornecedores.get), len(dados))

        fornecedores2 = Fornecedores()
        fornecedores2.get()
        self.assertEqual(len(fornecedores2.get), len(dados))
        fornecedores2.get(texto_pesquisa="dor 1")
        self.assertEqual(len(fornecedores2.get), 1)
        fornecedores2.get(texto_pesquisa="851")
        self.assertEqual(len(fornecedores2.get), 1)
        fornecedores2.get(texto_pesquisa="Marca 2")
        self.assertEqual(len(fornecedores2.get), 1)

    def test_bulk_upsert_load_error_rollback(self):
        fornecedores = Fornecedores()
        fornecedores.delete_all()
        fornecedores.get = [Fornecedor(**fornecedor) for fornecedor in dados] + [
            Fornecedor(nome="Fornecedor inválido 1", cnpj=cnpj_ok)
        ]
        # must give an validation error
        self.assertRaises(ValidationException, fornecedores.save)

        fornecedores2 = Fornecedores()
        fornecedores2.get()
        # all saves must be rolled back
        self.assertEqual(len(fornecedores2.get), 0)
