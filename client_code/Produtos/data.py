from ..utils.local_cache import prod_atrib_prefix, get_cache
from ..Globals import AttributeDict

atributos_produtos = {
    "departamentos": "Departamento",
    "classificacoes": "Classificacao",
    "marcas": "Marca",
    "tamanho_grupos": "ProdutoTamanhoGrupo",
    "cor_grupos": "ProdutoCorGrupo",
    "grupos": "Grupo",
    "modelos": "Modelo",
    "materiais": "Material",
    "tamanhos": "ProdutoTamanho",
    "cores": "ProdutoCor",
}


def first_if_list(the_var):
    if type(the_var) == list and len(the_var):
        the_var = the_var[0]
    return the_var


def get_tamanhos_produto(produtos_estoque):
    tamanhos = [pe["ProdutoTamanho"] for pe in produtos_estoque]
    dict_tuples = [tuple(d.items()) for d in tamanhos]
    deduplicated = set(dict_tuples)
    back_to_dicts = [dict(i) for i in deduplicated]
    sorted_list = sorted(back_to_dicts, key=lambda d: d["Ordem"])
    return sorted_list


def get_tamanhos_nome(tamanhos):
    return [t["NomeProdutoTamanho"] for t in tamanhos]


def get_cores_produto(produtos_estoque):
    cores = [pe["ProdutoCor"] for pe in produtos_estoque]
    dict_tuples = [
        (
            tuple(d.items())
            if d
            else tuple({"CodigoProdutoCor": None, "NomeProdutoCor": "-"}.items())
        )
        for d in cores
    ]
    deduplicated = set(dict_tuples)
    back_to_dicts = [dict(i) for i in deduplicated]
    sorted_list = sorted(back_to_dicts, key=lambda d: d["NomeProdutoCor"])
    return sorted_list


def get_cores_nome(cores):
    return [c["NomeProdutoCor"] for c in cores]


def remap_produto_list(produto):
    grupo_modelo_material = produto["Grupo"]["NomeGrupo"]
    if produto["Modelo"]:
        grupo_modelo_material += " " + produto["Modelo"]["NomeModelo"]
    if produto["Material"]:
        grupo_modelo_material += " " + produto["Material"]["NomeMaterial"]
    refs = produto["ReferenciaFabricante"] if produto["ReferenciaFabricante"] else "(EM BRANCO)"
    if produto["Referencias"] and len(produto["Referencias"]):
        for ref in produto["Referencias"]:
            refs += " " + ref["ReferenciaProduto"]
    anexo_padrao = [a for a in produto["Anexo"] if a["Padrao"]]

    cores = get_cores_produto(produto["ProdutoEstoque"])
    tamanhos = get_tamanhos_produto(produto["ProdutoEstoque"])

    resp = {
        "CodigoProduto": produto["CodigoProduto"],
        "Departamento": produto["Departamento"]["NomeDepartamento"],
        "Classificacao": produto["Classificacao"]["NomeClassificacao"],
        "GrupoModeloMaterial": grupo_modelo_material,
        "Marca": produto["Marca"]["NomeMarca"],
        "Referencia": refs,
        "CorFornecedor": produto["CorFornecedor"] if produto["CorFornecedor"] else "",
        "Complemento": produto["Complemento"],
        "Anotacao": produto["Anotacao"] if produto["Anotacao"] else "",
        "Cores": ", ".join(get_cores_nome(cores)),
        "Tamanhos": ", ".join(get_tamanhos_nome(tamanhos)),
        "ImagemThumb": anexo_padrao[0]["Thumb"] if len(anexo_padrao) else None,
        "ImagemUrl": anexo_padrao[0]["Url"] if len(anexo_padrao) else None,
        "ProdutoCompleto": produto,
    }

    search_fields = [
        "CodigoProduto",
        "Departamento",
        "Classificacao",
        "GrupoModeloMaterial",
        "Marca",
        "Referencia",
        "Complemento",
        "Anotacao",
        "Cores",
        "Tamanhos",
    ]
    resp["BuscaProduto"] = " ".join([str(resp[k]) for k in search_fields])
    return resp


def get_items_produtos_atributos(
    CodigoGrupo=None,
    CodigoProdutoTamanhoGrupo=None,
    CodigoProdutoCorGrupo=None,
):
    CodigoGrupo = first_if_list(CodigoGrupo)
    CodigoProdutoTamanhoGrupo = first_if_list(CodigoProdutoTamanhoGrupo)
    CodigoProdutoCorGrupo = first_if_list(CodigoProdutoCorGrupo)

    # 1st step: gather raw data
    atributos = [
        "departamentos",
        "classificacoes",
        "marcas",
        "grupos",
        "tamanho_grupos",
        "cor_grupos",
    ]
    data = {atributo: get_cache(prod_atrib_prefix, atributo) for atributo in atributos}

    grupo = next(
        filter(lambda g: g["CodigoGrupo"] == CodigoGrupo, data["grupos"]), None
    )
    data["modelos"] = [r["Modelo"] for r in grupo["ModeloGrupo"]] if grupo else []
    data["materiais"] = [r["Material"] for r in grupo["MaterialGrupo"]] if grupo else []

    tamanho_grupo = next(
        filter(
            lambda g: g["CodigoProdutoTamanhoGrupo"] == CodigoProdutoTamanhoGrupo,
            data["tamanho_grupos"],
        ),
        None,
    )
    data["tamanhos"] = tamanho_grupo["ProdutoTamanho"] if tamanho_grupo else []

    cor_grupo = next(
        filter(
            lambda g: g["CodigoProdutoCorGrupo"] == CodigoProdutoCorGrupo,
            data["cor_grupos"],
        ),
        None,
    )
    data["cores"] = cor_grupo["ProdutoCor"] if cor_grupo else []

    # 2nd step: convert raw data into select items tuples
    atributos += ["modelos", "materiais", "tamanhos", "cores"]
    items = AttributeDict()
    for atributo in atributos:
        items[atributo] = []
        for i in data[atributo]:
            nome = atributos_produtos[atributo]
            item = (i["Nome" + nome], i["Codigo" + nome])
            items[atributo].append(item)
    return items


def get_grupo_modelos():
    grupos = get_cache(prod_atrib_prefix, "grupos")
    return {
        grupo["CodigoGrupo"]: [
            (r["Modelo"]["NomeModelo"], r["Modelo"]["CodigoModelo"])
            for r in grupo["ModeloGrupo"]
        ]
        + [("---", None)]
        for grupo in grupos
    }


def get_grupo_materiais():
    grupos = get_cache(prod_atrib_prefix, "grupos")
    return {
        grupo["CodigoGrupo"]: [
            (r["Material"]["NomeMaterial"], r["Material"]["CodigoMaterial"])
            for r in grupo["MaterialGrupo"]
        ]
        + [("---", None)]
        for grupo in grupos
    }


def remap_produto_edit(produto):
    return {
        "CodigoProduto": produto["CodigoProduto"],
        "CodigoDepartamento": produto["CodigoDepartamento"],
        "CodigoClassificacao": produto["CodigoClassificacao"],
        "CodigoGrupo": produto["CodigoGrupo"],
        "CodigoModelo": produto["CodigoModelo"],
        "CodigoMaterial": produto["CodigoMaterial"],
        "CodigoMarca": produto["CodigoMarca"],
        "ReferenciaFabricante": produto["ReferenciaFabricante"],
        "Complemento": produto["Complemento"],
        "CodigoProdutoTamanhoGrupo": produto["CodigoProdutoTamanhoGrupo"],
        "CodigoProdutoCorGrupo": produto["CodigoProdutoCorGrupo"],
        "Anotacao": produto["Anotacao"],
        "Referencias": [r["ReferenciaProduto"] for r in produto["Referencias"]],
        "ProdutoAtributoProduto": [
            a["AtributoProduto"]["CodigoAtributoProduto"]
            for a in produto["ProdutoAtributoProduto"]
        ],
        "ValorCusto": produto["ProdutoCompra"]["ValorCusto"],
        "ValorVenda": (
            produto["ProdutoPreco"][0]["ValorVenda"]
            if len(produto["ProdutoPreco"])
            else None
        ),
        "CodigoCor": list(
            set([pe["CodigoProdutoCor"] for pe in produto["ProdutoEstoque"]])
        ),
        "CodigoTamanho": list(
            set([pe["CodigoProdutoTamanho"] for pe in produto["ProdutoEstoque"]])
        ),
    }
