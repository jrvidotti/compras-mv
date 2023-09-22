import anvil.server

from .DataRow import DataRow, Field, has_min_length, has_valid_cnpj, is_email, is_required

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
        Field("nome", str, [is_required(), has_min_length(3, "Deve ter mais que 3 caracteres")]),
        Field("cnpj", str, [is_required(), has_valid_cnpj()]),
        Field("codigo_tagone", str),
        Field("contatos", list[Contato]),
        Field("marcas", list[str], [is_required(), has_min_length(1, "Deve ser informada ao menos uma marca")]),
        Field("tags", list[str]),
        Field("divisoes", list[str], options=enums["divisoes"]),
    ]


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
