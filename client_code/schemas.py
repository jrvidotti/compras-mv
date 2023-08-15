import anvil.server
from anvil_extras import zod as z
from datetime import date, timedelta
from .utils import validateCnpj, to_upper

divisoes = ["MASC", "FEM", "INF", "CMB", "ORP", "BAGAGEM", "ESPORT"]
tipos_frete = ["", "CIF", "FOB", "Dividido"]

inputs_fornecedor = [
    {
        "key": "razao_social",
        "type": "text",
        "label": "Razão social",
    },
    [
        {
            "key": "cnpj",
            "type": "text",
            "label": "CNPJ",
            "mask": "00.000.000/0000-00",
        },
        {
            "key": "codigo_tagone",
            "type": "text",
            "label": "Código TagOne",
            "mask": "000000000000000",
        },
    ],
    [
        {
            "key": "marcas",
            "type": "text_list",
            "label": "Marcas",
        },
        {
            "key": "tags",
            "type": "text_list",
            "label": "Tags",
        },
    ],
    [
        {
            "key": "divisoes",
            "type": "multi_select",
            "label": "Divisões",
            "options": divisoes,
            "tooltip": "Quais divisões de compra são atendidas por esse fornecedor",
        },
        {
            "key": "obs",
            "type": "text_area",
            "label": "Observações",
        },
    ],
    {
        "type": "section",
        "label": "Contatos",
        "key": "contatos",
        "content": [
            [
                {
                    "key": "contatos.1.nome",
                    "type": "text",
                    "label": "Nome",
                },
                {
                    "key": "contatos.1.telefone",
                    "type": "tel",
                    "label": "Telefone",
                    "mask": "00 00000-0000",
                },
                {
                    "key": "contatos.1.email",
                    "type": "email",
                    "label": "E-mail",
                },
                {
                    "key": "contatos.1.obs",
                    "type": "text",
                    "label": "Obs",
                },
            ],
        ],
    },
    {
        "type": "section",
        "label": "Condições",
        "key": "condicoes",
        "content": [
            [
                {
                    "key": "condicoes.prazo_pagto",
                    "type": "text_list",
                    "label": "Prazo de pagamento",
                },
                {
                    "key": "condicoes.desconto_com",
                    "type": "text_list",
                    "label": "Desconto comercial",
                },
                {
                    "key": "condicoes.desconto_financ",
                    "type": "number",
                    "label": "Desconto financeiro",
                },
            ],
            [
                {
                    "key": "condicoes.frete",
                    "type": "select",
                    "label": "Tipo de frete",
                    "options": tipos_frete,
                },
                {
                    "key": "condicoes.perc_frete",
                    "type": "number",
                    "label": "% frete",
                    "tooltip": "Percentual de frete para simulação de custo",
                },
            ],
            [
                {
                    "key": "condicoes.taxa_divisao",
                    "type": "number",
                    "label": "Taxa divisão",
                    "tooltip": "NF",
                },
                {
                    "key": "condicoes.obs",
                    "type": "text_area",
                    "label": "Obs. condições",
                },
            ],
        ],
    },
    {
        "type": "section",
        "label": "Outras informações",
        "key": "outras_informacoes",
        "content": [
            [
                {
                    "key": "outras_informacoes.perc_cred_icms",
                    "type": "number",
                    "label": "% crédito ICMS",
                },
                {
                    "key": "outras_informacoes.tempo_faturamento",
                    "type": "number",
                    "label": "Tempo p/ faturamento",
                },
                {
                    "key": "outras_informacoes.tempo_entrega",
                    "type": "number",
                    "label": "Tempo p/ entrega",
                },
            ],
            [
                {
                    "key": "outras_informacoes.eh_simples_nacional",
                    "type": "checkbox",
                    "label": "É Simples Nacional?",
                },
                {
                    "key": "outras_informacoes.eh_pronta_entrega",
                    "type": "checkbox",
                    "label": "É pronta entrega?",
                },
                {
                    "key": "outras_informacoes.fatura_por_sku",
                    "type": "checkbox",
                    "label": "Fatura por SKU?",
                },
            ],
            [
                {
                    "key": "outras_informacoes.utiliza_getin",
                    "type": "checkbox",
                    "label": "Utiliza GETIN/EAN",
                },
                {
                    "key": "outras_informacoes.etiqueta_com_referencia",
                    "type": "checkbox",
                    "label": "Etiqueta possui referência?",
                },
                {
                    "key": "outras_informacoes.envia_etiquetado",
                    "type": "checkbox",
                    "label": "Envia etiquetado",
                },
            ],
            [
                {
                    "key": "outras_informacoes.politica_desconto_titulo",
                    "type": "text",
                    "label": "Política de desconto de título",
                },
                {
                    "key": "outras_informacoes.markup_padrao",
                    "type": "number",
                    "label": "Markup padrão",
                },
            ],
        ],
    },
]

schema_contato = z.typed_dict({
    "nome": z.string().optional(),
    "telefone": z.string().optional(),
    "email": z.string().optional(),
    "obs": z.string().optional(),
})

schema_fornecedor = z.typed_dict(
    {
        # "_id": "64cfa6874c135d921d12bb29",
        "razao_social": (z.string()
                         .min(3, message="Razão social é obrigatória")
                        .strip()
                        .transform(to_upper)),
                        # .refine(lambda s: s != "Admin", message="You can't be an admin"),
        "cnpj": z.string().refine(validateCnpj, message="CNPJ inválido"),
        "codigo_tagone": z.string().optional(),
        "tags": z.list(z.string()).optional(),
        "marcas": z.list(z.string()).min(1, message="É necessário ao menos uma marca"),
        "divisoes": z.list(z.enum(divisoes, invalid_type_error="Opção inválida")),
        "contatos": z.typed_dict({
            "1": schema_contato.optional(),
            "2": schema_contato.optional(),
            "3": schema_contato.optional(),
        }).optional(),
        "condicoes": z.typed_dict(
            {
                "prazo_pagto": z.list(
                    z.coerce.integer(invalid_type_error="Prazos devem ser dias")
                ).optional(),
                "desconto_com": z.list(
                    z.coerce.integer(invalid_type_error="Descontos devem ser números")
                ).optional(),
                "desconto_financ": z.number().optional(),
                "frete": z.enum(
                    tipos_frete, invalid_type_error="Opção inválida"
                ).optional(),
                "perc_frete": z.number().optional(),
                "taxa_divisao": z.number().optional(),
                "obs": z.string().optional(),
            }
        ),
        "outras_informacoes": z.typed_dict(
            {
                "eh_simples_nacional": z.boolean().not_required(),
                "perc_cred_icms": z.number().optional(),
                "tempo_faturamento": z.integer(
                    invalid_type_error="Informe um número inteiro"
                ).optional(),
                "tempo_entrega": z.integer(
                    invalid_type_error="Informe um número inteiro"
                ).optional(),
                "eh_pronta_entrega": z.boolean().not_required(),
                "fatura_por_sku": z.boolean().not_required(),
                "utiliza_getin": z.boolean().not_required(),
                "etiqueta_com_referencia": z.boolean().not_required(),
                "envia_etiquetado": z.boolean().not_required(),
                "politica_desconto_titulo": z.string().optional(),
                "markup_padrao": z.number().optional(),
            }
        ),
        "politica_defeito": z.typed_dict(
            {
                "prazo": z.string().optional(),
                "tipo": z.string().optional(),
                "forma_ressarcimento": z.string().optional(),
                "responsavel": z.string().optional(),
                "obs": z.string().optional(),
            }
        ),
        "obs": z.string().optional(),
    }
)
