import io
import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
import json

try:
    from apps.ComprasMV.client_code.Globals.auth import check_user_authorisation
    from apps.ComprasMV.client_code.Globals.exceptions import NotFoundException
    from apps.ComprasMV.server_code.tagone.produtos import TagoneProdutosClient
except:
    from ..Globals.auth import check_user_authorisation
    from ..Globals.exceptions import NotFoundException
    from ..tagone.produtos import TagoneProdutosClient
    from ..tagone import tagone_post, tagone_get


@anvil.server.callable
def get_all_produtos_atributos():
    check_user_authorisation("produtos.read")
    client = TagoneProdutosClient()
    print(f"now: {datetime.now()}")
    cache_prefix = "produtos"
    atributos = [
        "departamentos",
        "classificacoes",
        "marcas",
        "tamanho_grupos",
        "cor_grupos",
        "grupos",
    ]
    data = {atributo: getattr(client, f"get_{atributo}")() for atributo in atributos}
    return data


@anvil.server.callable
def get_produtos(filters: dict, expand_relations=True, expand_produto_estoque=True):
    check_user_authorisation("produtos.read")
    client = TagoneProdutosClient()
    filterStr = "Situacao eq true"
    lists = [
        "CodigoDepartamento",
        "CodigoClassificacao",
        "CodigoGrupo",
        "CodigoModelo",
        "CodigoMaterial",
        "CodigoMarca",
    ]
    for key in [k for k in filters.keys() if k in lists]:
        if filters[key]:
            if isinstance(filters[key], list) and len(filters[key]) > 0:
                str_list = ",".join([str(f) for f in filters[key]])
                filterStr += f" and {key} in ({str_list})"
            else:
                filterStr += f" and {key} eq {filters[key]}"

    if "RefComplemento" in filters and filters["RefComplemento"]:
        filterStr += (
            f" and (contains(ReferenciaFabricante,'{filters['RefComplemento']}')"
        )
        filterStr += f" or Referencias/any(ref: contains(ref/ReferenciaProduto,'{filters['RefComplemento']}'))"
        filterStr += f" or (contains(Complemento,'{filters['RefComplemento']}')))"

    if "MaxDiasProduto" in filters and filters["MaxDiasProduto"]:
        max_data = str(datetime.now() - timedelta(days=int(filters["MaxDiasProduto"])))[
            :10
        ]
        filterStr += f" and (DataCriacao ge {max_data} or ProdutoCompra/DataUltimaCompra ge {max_data})"
    print(f"filterStr: {filterStr}")

    expand = (
        ["ProdutoCompra", "ProdutoPreco", "Referencias", "Anexo"]
        if not expand_relations
        else None
    )
    if expand and expand_produto_estoque:
        expand += ["ProdutoEstoque"]

    produtos = client.get_produtos(filters=filterStr, expand=expand)
    for p in produtos:
        anexos = p.get("Anexo", [])
        if len(anexos):
            p["AnexoPadrao"] = {"Url": anexos[0]["Url"], "Thumb": anexos[0]["Thumb"]}
        else:
            p["AnexoPadrao"] = {"Url": "", "Thumb": ""}
        referencias = [r["ReferenciaProduto"] for r in p.get("Referencias", [])]
        p["ReferenciaProduto"] = " ".join(referencias)

    return produtos


@anvil.server.callable
def get_produto_by_codigo(codigo_produto: int):
    check_user_authorisation("produtos.read")
    if not codigo_produto:
        raise NotFoundException()
    client = TagoneProdutosClient()
    return client.get_produto_by_codigo(codigo=codigo_produto)


@anvil.server.callable
def upsert_produto(data):
    print(f"upsert_produto: {data}")
    payload = {
        "CodigoProduto": data.get("CodigoProduto", 0) or 0,
        "CodigoDepartamento": data.get("CodigoDepartamento"),
        "CodigoClassificacao": data.get("CodigoClassificacao"),
        "CodigoGrupo": data.get("CodigoGrupo"),
        "CodigoModelo": data.get("CodigoModelo"),
        "CodigoMarca": data.get("CodigoMarca"),
        "CodigoTributacaoGrupo": data.get("CodigoTributacaoGrupo", 1) or 1,
        "CodigoProdutoTamanhoGrupo": data.get("CodigoProdutoTamanhoGrupo"),
        "CodigoGrupoFornecedor": data.get("CodigoGrupoFornecedor"),
        "ReferenciaFabricante": data.get("ReferenciaFabricante"),
        "CorFornecedor": data.get("CorFornecedor"),
        "Complemento": data.get("Complemento"),
        # "NomeProduto": "TESsdddddd",
        "Anotacao": data.get("Anotacao"),
        "Referencias": data.get("Referencias", []),
        "ProdutoAtributoProduto": data.get("ProdutoAtributoProduto", []),
        "ProdutoCompra": {
            "CodigoProduto": data.get("CodigoProduto", 0) or 0,
            "ValorCusto": data.get("ValorCusto"),
            "DataUltimaCompra": data.get("DataUltimaCompra"),
        },
        "ProdutoPreco": [
            {
                "CodigoTabelaPreco": 1,
                "CodigoEmpresa": None,
                "ValorVenda": data.get("ValorVenda"),
                "TabelaPreco": {
                    "NomeTabelaPreco": "PREÇO BASE",
                    "MarkupSugerido": 2.2,
                    "MarkupMinimo": 1.7,
                },
            }
        ],
        "ComissaoProduto": [],
        "DataCriacao": "0001-01-01T00:00:00Z",
        "DataAlteracao": "0001-01-01T00:00:00Z",
        "Situacao": True,
        "BitSincronia": 0,
    }
    # TODO: return ValorCusto e ValorVenda - ?$expand=ProdutoCompra,ProdutoPreco
    resp = tagone_post("/Produto", payload)

    if resp.get("Tipo") == "error":
        raise Exception(resp.get("Message"))

    if resp.get("CodigoProduto"):
        del resp["@odata.context"]
        return resp
    else:
        print(f"Erro ao gravar: {resp}")
        raise Exception("Erro ao gravar")
