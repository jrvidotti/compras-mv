from collections import namedtuple
import anvil.server

from .DataRow import (
    DataRow,
    Field,
    has_min_length,
    has_valid_cnpj,
    is_email,
    is_required,
)

enums = {}
enums["divisoes"] = ["MASC", "FEM", "INF", "CMB", "ORP", "BAGAGEM", "ESPORT"]
enums["tipos_frete"] = ["CIF", "FOB", "Dividido"]


@anvil.server.portable_class
class Contato(DataRow):
    fields = [
        Field("nome", str, [is_required()]),
        Field("telefone", str),
        Field("email", str, [is_email()]),
        Field("obs", str),
    ]


@anvil.server.portable_class
class Fornecedor(DataRow):
    fields = [
        Field("id", str),
        Field(
            "nome",
            str,
            [is_required(), has_min_length(3, "Deve ter mais que 3 caracteres")],
        ),
        Field("cnpj", str, [is_required(), has_valid_cnpj()]),
        Field("codigo_tagone", str),
        #### TypeError: 'type' object is not subscriptable (se tipo = list, fornecer argumento do subtipo)
        # Field("contatos", list[Contato]),
        # Field("marcas", list[str], [is_required(), has_min_length(1, "Deve ser informada ao menos uma marca")]),
        # Field("tags", list[str]),
        # Field("divisoes", list[str], options=enums["divisoes"]),
    ]


class Fornecedores(list):
    Single = Fornecedor
    default_sort_column = "nome"
    search_fields = [
        "nome",
        "cnpj",
        "codigo_tagone",
        "contatos",
        "marcas",
        "tags",
        "divisoes",
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.search_text = ""
        self.set_order_by(self.default_sort_column)

    def set_order_by(self, value):
        # sort must be:
        # - a list of dicts ({'colum_name': str, 'ascending': bool})
        # - a list of strings (field names)
        # - a string (comma separated fields)
        if not value:
            self.order_by = [
                {"column_name": self.default_sort_column, "ascending": True}
            ]
            return

        lst = None
        print(f"set_order_by: {value}")
        if isinstance(value, list):
            if isinstance(value[0], str):
                lst = [{"column_name": field, "ascending": True} for field in value]
            elif not len(value) or isinstance(value[0], dict):
                lst = value
        elif isinstance(value, str):
            lst = []
            for field in value.split(","):
                terms = (field.strip() + " asc").split(" ")
                column_name = terms[0]
                ascending = terms[1] != "desc"
                if column_name not in self.search_fields:
                    raise ValueError(f"Invalid field name: {field}")
                lst.append({"column_name": column_name, "ascending": ascending})
        if not lst:
            raise ValueError("Invalid order_by value")
        self.order_by = lst

    def get(self, search_text: str = ""):
        self.search_text = search_text
        # self.set_order_by(order_by)
        self.clear()
        lst = anvil.server.call(
            f"{self.Single.__name__.lower()}_list",
            search_text=self.search_text,
            order_by=self.order_by,
        )
        self.extend(lst)
        return self


#         "divisoes": z.list(z.enum(enums["divisoes"], invalid_type_error="Opção inválida")),
#         "contato_1": schemas[consts.contato],
#         "contato_2": schemas[consts.contato],
#         "contato_3": schemas[consts.contato],
#         "condicoes": z.typed_dict(
#             {
#                 "prazo_pagto": z.list(z.coerce.integer(invalid_type_error="Prazos devem ser dias")).optional(),
#                 "desconto_com": z.list(z.coerce.integer(invalid_type_error="Descontos devem ser números")).optional(),
#                 "desconto_financ": z.number().optional(),
#                 "frete": z.enum(enums["tipos_frete"], invalid_type_error="Opção inválida").optional(),
#                 "perc_frete": z.number().optional(),
#                 "taxa_divisao": z.number().optional(),
#                 "obs": z.string().optional(),
#             }
#         ),
#         "outras_informacoes": z.typed_dict(
#             {
#                 "eh_simples_nacional": z.boolean().not_required(),
#                 "perc_cred_icms": z.number().optional(),
#                 "tempo_faturamento": z.integer(invalid_type_error="Informe um número inteiro").optional(),
#                 "tempo_entrega": z.integer(invalid_type_error="Informe um número inteiro").optional(),
#                 "eh_pronta_entrega": z.boolean().not_required(),
#                 "fatura_por_sku": z.boolean().not_required(),
#                 "utiliza_getin": z.boolean().not_required(),
#                 "etiqueta_com_referencia": z.boolean().not_required(),
#                 "envia_etiquetado": z.boolean().not_required(),
#                 "politica_desconto_titulo": z.string().optional(),
#                 "markup_padrao": z.number().optional(),
#             }
#         ),
#         "politica_defeito": z.typed_dict(
#             {
#                 "prazo": z.string().optional(),
#                 "tipo": z.string().optional(),
#                 "forma_ressarcimento": z.string().optional(),
#                 "responsavel": z.string().optional(),
#                 "obs": z.string().optional(),
#             }
#         ),
#         "obs": z.string().optional(),
#     }
# )
