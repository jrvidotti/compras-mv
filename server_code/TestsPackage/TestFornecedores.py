import json
import sys
import unittest
from unittest import TestCase

import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
import anvil.users
from anvil.tables import app_tables
import anvil.tables.query as q
import anvil.tables as tables
import anvil.server


try:
    from apps.ComprasMV.client_code.Globals.DataRow import ValidationErrors
    from apps.ComprasMV.client_code.Globals.Fornecedor import Fornecedor, Contato
    from apps.ComprasMV.client_code.Globals.exceptions import NotFoundException
except:
    from ..Globals.DataRow import ValidationErrors
    from ..Globals.Fornecedor import Fornecedor, Contato
    from ..Globals.exceptions import NotFoundException


cnpj_ok = "54.812.806/0001-03"
cnpj_errado = "11.111.111/1111-11"


@anvil.server.callable
def run_tests():
    # unittest.main(exit=False)
    test = unittest.TestLoader().loadTestsFromTestCase(TestsFornecedor)
    unittest.TextTestRunner(stream=sys.stdout).run(test)


class TestsFornecedor(TestCase):
    def setUp(self) -> None:
        app_tables.fornecedores.delete_all_rows()

    def test_fornecedor_validate_1(self):
        f = Fornecedor(nome="Fornecedor 1", cnpj=cnpj_ok, marcas=["Marca 1", "Marca 2"])
        self.assertEqual(f.nome, "Fornecedor 1")
        self.assertEqual(f.cnpj, cnpj_ok)
        try:
            f.validate()
        except ValidationErrors as e:
            self.fail(e)

    def test_fornecedor_validate_2(self):
        f = Fornecedor(nome="Fornecedor inválido 2", cnpj=cnpj_errado, marcas=["Marca 1"])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(("cnpj", "CNPJ inválido"), [(e.field, e.msg) for e in e.errors])

    def test_fornecedor_validate_3(self):
        f = Fornecedor(cnpj=cnpj_ok, marcas=["Marca 1"])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(("nome", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors])

    def test_fornecedor_validate_4(self):
        f = Fornecedor(nome="Fornecedor inválido 3", cnpj=cnpj_ok)
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(("marcas", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors])

    def test_fornecedor_validate_5(self):
        f = Fornecedor(nome="Fornecedor inválido 3", cnpj=cnpj_ok, marcas=[])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(("marcas", "Deve ser informada ao menos uma marca"), [(e.field, e.msg) for e in e.errors])

    def test_fornecedor_validate_6(self):
        f = Fornecedor(nome="Fornecedor inválido 5", cnpj=cnpj_ok, marcas=["Teste"], contatos=[""])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(("contatos", "Tipo inválido"), [(e.field, e.msg) for e in e.errors])

    def test_fornecedor_validate_7(self):
        f = Fornecedor(nome="Fornecedor inválido 6", cnpj=cnpj_ok, marcas=["Teste"], contatos=[Contato()])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(("contatos.0.nome", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors])

    def test_fornecedor_validate_8(self):
        f = Fornecedor(cnpj=cnpj_errado, marcas=[], contatos=[Contato()])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(("nome", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors])
            self.assertIn(("cnpj", "CNPJ inválido"), [(e.field, e.msg) for e in e.errors])
            self.assertIn(("marcas", "Deve ser informada ao menos uma marca"), [(e.field, e.msg) for e in e.errors])
            self.assertIn(("contatos.0.nome", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors])

    def test_fornecedor_save_1(self):
        f = Fornecedor(
            nome="Fornecedor 1",
            cnpj=cnpj_ok,
            marcas=["Marca 1", "Marca 2"],
            contatos=[Contato(nome="Contato 1", telefone="123456789")],
        )
        f.save()
        self.assertIsNotNone(f.id)

        f2 = Fornecedor.get_by_id(f.id)
        self.assertDictEqual(f.to_dict(), f2.to_dict())

        f2.delete()
        self.assertIsNone(f2.id)
        print(f"f2.id: {f2.id}, f.id: {f.id}")
        self.assertRaises(NotFoundException, Fornecedor.get_by_id, f.id)

    # def test_success(self):
    #     # test interactions with the database
    #     fornecedor = Fornecedor(**dados[0])
    #     fornecedor.save()
    #     self.assertIsNotNone(fornecedor.id)

    #     fornecedor2 = Fornecedor.get_by_id(fornecedor._id)
    #     self.assertDictEqual(fornecedor.to_json(), fornecedor2.to_json())

    #     # test update
    #     fornecedor.nome = "Fornecedor 1 - atualizado"
    #     fornecedor.save()

    #     fornecedor2 = Fornecedor.get_by_id(fornecedor._id)
    #     self.assertDictEqual(fornecedor.to_json(), fornecedor2.to_json())

    #     # test delete
    #     id = fornecedor._id
    #     fornecedor.delete()
    #     self.assertRaises(NotFoundException, Fornecedor.get_by_id, id)

    # def test_bulk_upsert_load_ok(self):
    #     fornecedores = Fornecedores()
    #     fornecedores.delete_all()
    #     fornecedores.list = [Fornecedor(**fornecedor) for fornecedor in dados]
    #     fornecedores.save()
    #     self.assertEqual(len(fornecedores.list), len(dados))

    #     fornecedores.list[0].save()
    #     self.assertEqual(len(fornecedores.list), len(dados))

    #     fornecedores.get()
    #     self.assertEqual(len(fornecedores.list), len(dados))

    #     fornecedores.save()
    #     self.assertEqual(len(fornecedores.list), len(dados))

    #     fornecedores2 = Fornecedores()
    #     fornecedores2.get()
    #     self.assertEqual(len(fornecedores2.list), len(dados))
    #     fornecedores2.get(texto_pesquisa="dor 1")
    #     self.assertEqual(len(fornecedores2.list), 1)
    #     fornecedores2.get(texto_pesquisa="851")
    #     self.assertEqual(len(fornecedores2.list), 1)
    #     fornecedores2.get(texto_pesquisa="Marca 2")
    #     self.assertEqual(len(fornecedores2.list), 1)

    # def test_bulk_upsert_load_error_rollback(self):
    #     fornecedores = Fornecedores()
    #     fornecedores.delete_all()
    #     fornecedores.list = [Fornecedor(**fornecedor) for fornecedor in dados] + [
    #         Fornecedor(nome="Fornecedor inválido 1", cnpj=cnpj_ok)
    #     ]
    #     # must give an validation error
    #     self.assertRaises(ValidationException, fornecedores.save)

    #     fornecedores2 = Fornecedores()
    #     fornecedores2.get()
    #     # all saves must be rolled back
    #     self.assertEqual(len(fornecedores2.list), 0)
