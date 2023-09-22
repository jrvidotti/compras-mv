import anvil.server

from .DataRow import DataRow, Field, has_min_length, has_valid_cnpj, is_required


@anvil.server.portable_class
class Contato(DataRow):
    fields = [
        Field("nome", str, [is_required()]),
        Field("telefone", str, []),
    ]


@anvil.server.portable_class
class Fornecedor(DataRow):
    fields = [
        Field("id", str, []),
        Field("nome", str, [is_required(), has_min_length(3, "Deve ter mais que 3 caracteres")]),
        Field("cnpj", str, [is_required(), has_valid_cnpj()]),
        Field("contatos", list[Contato], []),
        Field("marcas", list[str], [is_required(), has_min_length(1, "Deve ser informada ao menos uma marca")]),
    ]
