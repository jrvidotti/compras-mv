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
    # from apps.ComprasMV.client_code.Globals.DataRow import ValidationErrors
    from apps.ComprasMV.client_code.Globals.Fornecedor import (
        Fornecedor,
        Contato,
        Fornecedores,
    )
    from apps.ComprasMV.client_code.Globals.exceptions import NotFoundException
except:
    # from ..Globals.DataRow import ValidationErrors
    from ..Globals.Fornecedor import Fornecedor, Contato, Fornecedores
    from ..Globals.exceptions import NotFoundException

cnpjs_ok = [
    "54.812.806/0001-03",
    "80.140.158/0001-04",
    "66.030.820/0001-34",
    "73.072.837/0001-10",
]
cnpj_ok = cnpjs_ok[0]
cnpj_errado = "11.111.111/1111-11"


@anvil.server.callable
def run_tests():
    # unittest.main(exit=False)
    test = unittest.TestLoader().loadTestsFromTestCase(TestsFornecedor)
    unittest.TextTestRunner(stream=sys.stdout).run(test)


def setUpModule():
    # this method is called before any test
    app_tables.fornecedores.delete_all_rows()
    # insert some data
    app_tables.fornecedores.add_row(
        nome="LPH INDUSTRIA E COMERCIO LTDA",
        cnpj=cnpjs_ok[0],
        marcas=["COBRA DAGUA"],
        contatos=[Contato(nome="MARIA", telefone="123456789")],
    )
    app_tables.fornecedores.add_row(
        nome="GRENDENE CALCADOS S/A",
        cnpj=cnpjs_ok[1],
        marcas=["GRENDHA", "CARTAGO", "IPANEMA", "RIDER"],
        contatos=[Contato(nome="JOSE", telefone="123456789")],
    )
    app_tables.fornecedores.add_row(
        nome="CALCADOS PEGADA LTDA",
        cnpj=cnpjs_ok[2],
        marcas=["PEGADA", "PGD"],
        contatos=[Contato(nome="JOAO", telefone="123456789")],
    )


def tearDownModule():
    # this method is called after any test
    print("Running tearDownModule")


class TestsFornecedor(TestCase):
    def setUp(self) -> None:
        # this method is called before each test
        pass

    def test_fornecedor_validate_1(self):
        f = Fornecedor(nome="Fornecedor 1", cnpj=cnpj_ok, marcas=["Marca 1", "Marca 2"])
        self.assertEqual(f.nome, "Fornecedor 1")
        self.assertEqual(f.cnpj, cnpj_ok)
        try:
            f.validate()
        except ValidationErrors as e:
            self.fail(e)

    def test_fornecedor_validate_2(self):
        f = Fornecedor(
            nome="Fornecedor inválido 2", cnpj=cnpj_errado, marcas=["Marca 1"]
        )
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(
                ("cnpj", "CNPJ inválido"), [(e.field, e.msg) for e in e.errors]
            )

    def test_fornecedor_validate_3(self):
        f = Fornecedor(cnpj=cnpj_ok, marcas=["Marca 1"])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(
                ("nome", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors]
            )

    def test_fornecedor_validate_4(self):
        f = Fornecedor(nome="Fornecedor inválido 3", cnpj=cnpj_ok)
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(
                ("marcas", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors]
            )

    def test_fornecedor_validate_5(self):
        f = Fornecedor(nome="Fornecedor inválido 3", cnpj=cnpj_ok, marcas=[])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(
                ("marcas", "Deve ser informada ao menos uma marca"),
                [(e.field, e.msg) for e in e.errors],
            )

    def test_fornecedor_validate_6(self):
        f = Fornecedor(
            nome="Fornecedor inválido 5", cnpj=cnpj_ok, marcas=["Teste"], contatos=[""]
        )
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(
                ("contatos", "Tipo inválido"), [(e.field, e.msg) for e in e.errors]
            )

    def test_fornecedor_validate_7(self):
        f = Fornecedor(
            nome="Fornecedor inválido 6",
            cnpj=cnpj_ok,
            marcas=["Teste"],
            contatos=[Contato()],
        )
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(
                ("contatos.0.nome", "Atributo obrigatório"),
                [(e.field, e.msg) for e in e.errors],
            )

    def test_fornecedor_validate_8(self):
        f = Fornecedor(cnpj=cnpj_errado, marcas=[], contatos=[Contato()])
        try:
            f.validate()
            self.fail("Deveria ter dado erro de validação")
        except ValidationErrors as e:
            self.assertIn(
                ("nome", "Atributo obrigatório"), [(e.field, e.msg) for e in e.errors]
            )
            self.assertIn(
                ("cnpj", "CNPJ inválido"), [(e.field, e.msg) for e in e.errors]
            )
            self.assertIn(
                ("marcas", "Deve ser informada ao menos uma marca"),
                [(e.field, e.msg) for e in e.errors],
            )
            self.assertIn(
                ("contatos.0.nome", "Atributo obrigatório"),
                [(e.field, e.msg) for e in e.errors],
            )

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

    def test_fornecedor_list(self):
        print("test_fornecedor_list")
        fs = Fornecedores()
        fs.get()
        self.assertEqual(len(fs), 3)
        self.assertEqual(fs[0].nome, "CALCADOS PEGADA LTDA")
        self.assertEqual(fs[1].nome, "GRENDENE CALCADOS S/A")
        self.assertEqual(fs[2].nome, "LPH INDUSTRIA E COMERCIO LTDA")

    def test_fornecedor_list_2(self):
        print("test_fornecedor_list_2")
        fs = Fornecedores()
        fs.set_order_by("nome desc, cnpj")
        fs.get(search_text="CALCADOS")
        self.assertEqual(len(fs), 2)
        self.assertEqual(fs[0].nome, "GRENDENE CALCADOS S/A")
        self.assertEqual(fs[1].nome, "CALCADOS PEGADA LTDA")
