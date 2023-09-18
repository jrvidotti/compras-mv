import unittest
from unittest import TestCase

import anvil.server

from ..Globals import *
from ..Globals.exceptions import ValidationException, NotFoundException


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


@anvil.server.callable
def run_tests():
    unittest.main(exit=False)
    
class TestsFornecedor(TestCase):
    def setUp(self) -> None:
        pass

    def test_add(self):
        # test functionalities that don't need to save or read from database
        fornecedor1 = Fornecedor(**dados[0])
        self.assertEqual(fornecedor1.nome, dados[0].nome)
        self.assertEqual(fornecedor1.to_json(), dados[0])
        self.assertEqual(fornecedor1.nome_cnpj, f"{dados[0].nome} - {dados[0].cnpj}")

    def test_invalid_fornecedor(self):
        fornecedor = Fornecedor(nome="Fornecedor inválido 1", cnpj=cnpj_ok)
        self.assertRaises(ValidationException, fornecedor.save)

        fornecedor = Fornecedor(nome="Fornecedor inválido 2", cnpj=cnpj_errado, marcas=["Marca 1"])
        self.assertRaises(ValidationException, fornecedor.save)

        fornecedor = Fornecedor(cnpj=cnpj_ok, marcas=["Marca 1"])
        self.assertRaises(ValidationException, fornecedor.save)

    def test_success(self):
        # test interactions with the database
        fornecedor = Fornecedor(**dados[0])
        fornecedor.save()
        self.assertIsNotNone(fornecedor._id)

        fornecedor2 = Fornecedor.get_by_id(fornecedor._id)
        self.assertDictEqual(fornecedor.to_json(), fornecedor2.to_json())

        # test update
        fornecedor.nome = "Fornecedor 1 - atualizado"
        fornecedor.save()

        fornecedor2 = Fornecedor.get_by_id(fornecedor._id)
        self.assertDictEqual(fornecedor.to_json(), fornecedor2.to_json())

        # test delete
        id = fornecedor._id
        fornecedor.delete()
        self.assertRaises(NotFoundException, Fornecedor.get_by_id, id)

    def test_bulk_upsert_load_ok(self):
        fornecedores = Fornecedores()
        fornecedores.delete_all()
        fornecedores.list = [Fornecedor(**fornecedor) for fornecedor in dados]
        fornecedores.save()
        self.assertEqual(len(fornecedores.list), len(dados))

        fornecedores.list[0].save()
        self.assertEqual(len(fornecedores.list), len(dados))

        fornecedores.get()
        self.assertEqual(len(fornecedores.list), len(dados))

        fornecedores.save()
        self.assertEqual(len(fornecedores.list), len(dados))

        fornecedores2 = Fornecedores()
        fornecedores2.get()
        self.assertEqual(len(fornecedores2.list), len(dados))
        fornecedores2.get(texto_pesquisa="dor 1")
        self.assertEqual(len(fornecedores2.list), 1)
        fornecedores2.get(texto_pesquisa="851")
        self.assertEqual(len(fornecedores2.list), 1)
        fornecedores2.get(texto_pesquisa="Marca 2")
        self.assertEqual(len(fornecedores2.list), 1)

    def test_bulk_upsert_load_error_rollback(self):
        fornecedores = Fornecedores()
        fornecedores.delete_all()
        fornecedores.list = [Fornecedor(**fornecedor) for fornecedor in dados] + [
            Fornecedor(nome="Fornecedor inválido 1", cnpj=cnpj_ok)
        ]
        # must give an validation error
        self.assertRaises(ValidationException, fornecedores.save)

        fornecedores2 = Fornecedores()
        fornecedores2.get()
        # all saves must be rolled back
        self.assertEqual(len(fornecedores2.list), 0)
