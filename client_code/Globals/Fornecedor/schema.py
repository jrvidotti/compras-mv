import anvil.server
from anvil_extras import zod as z

from ...Globals import AttributeDict
from ..utils import validateCnpj, to_upper

enums = AttributeDict()
enums.divisoes = ["MASC", "FEM", "INF", "CMB", "ORP", "BAGAGEM", "ESPORT"]
enums.tipos_frete = ["CIF", "FOB", "Dividido"]

contato_schema = z.typed_dict(
    {
        "nome": z.string().optional(),
        "telefone": z.string().optional(),
        "email": z.string().email().or_(z.literal("")).optional(),
        "obs": z.string().optional(),
    }
)

fornecedor_schema = z.typed_dict(
    {
        # "_id": z.string().optional().not_required(),
        "nome": (z.string().min(3, message="Nome é obrigatório").strip().transform(to_upper)),
        # .refine(lambda s: s != "Admin", message="You can't be an admin"),
        "cnpj": z.string().refine(validateCnpj, message="CNPJ inválido"),
        "codigo_tagone": z.string().optional().not_required(),
        "tags": z.list(z.string()).optional().not_required(),
        "marcas": z.list(z.string(), required_error="É necessário ao menos uma marca").min(
            1, message="É necessário ao menos uma marca"
        ),
        "divisoes": z.list(z.enum(enums["divisoes"], invalid_type_error="Opção inválida")).not_required(),
        "contato_1": contato_schema.not_required(),
        "contato_2": contato_schema.not_required(),
        "contato_3": contato_schema.not_required(),
        "condicoes": z.typed_dict(
            {
                "prazo_pagto": z.list(z.coerce.integer(invalid_type_error="Prazos devem ser dias")).optional(),
                "desconto_com": z.list(z.coerce.integer(invalid_type_error="Descontos devem ser números")).optional(),
                "desconto_financ": z.number().optional(),
                "frete": z.enum(enums["tipos_frete"], invalid_type_error="Opção inválida").optional(),
                "perc_frete": z.number().optional(),
                "taxa_divisao": z.number().optional(),
                "obs": z.string().optional(),
            }
        ).not_required(),
        "outras_informacoes": z.typed_dict(
            {
                "eh_simples_nacional": z.boolean().not_required(),
                "perc_cred_icms": z.number().optional(),
                "tempo_faturamento": z.integer(invalid_type_error="Informe um número inteiro").optional(),
                "tempo_entrega": z.integer(invalid_type_error="Informe um número inteiro").optional(),
                "eh_pronta_entrega": z.boolean().not_required(),
                "fatura_por_sku": z.boolean().not_required(),
                "utiliza_getin": z.boolean().not_required(),
                "etiqueta_com_referencia": z.boolean().not_required(),
                "envia_etiquetado": z.boolean().not_required(),
                "politica_desconto_titulo": z.string().optional(),
                "markup_padrao": z.number().optional(),
            }
        ).not_required(),
        "politica_defeito": z.typed_dict(
            {
                "prazo": z.string().optional(),
                "tipo": z.string().optional(),
                "forma_ressarcimento": z.string().optional(),
                "responsavel": z.string().optional(),
                "obs": z.string().optional(),
            }
        ).not_required(),
        "obs": z.string().optional().not_required(),
    }
)
