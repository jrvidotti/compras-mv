import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from itertools import chain, groupby

def sum_qtde_cores_empresas(pedido_produto_estoque, codigo_cor):
    key_func = lambda k: k["CodigoEmpresa"]

    filtered_list = [
        ppe["PedidoProdutoEstoqueEmpresa"]
        for ppe in pedido_produto_estoque
        if ((not codigo_cor and not ppe["ProdutoEstoque"]["ProdutoCor"]) 
            or ppe["ProdutoEstoque"]["ProdutoCor"]["CodigoProdutoCor"] == codigo_cor)
    ]
    
    list_qtde = sorted(chain(*filtered_list), key=key_func)
    
    sum_qtde = {}
    for key, value in groupby(list_qtde, key_func):
        sum_qtde[key] = sum(v["Quantidade"] for v in value)

    return sum_qtde

def get_pedido_grades(pedido):
    x = []
    for pp in pedido["PedidoProduto"]:
        for ppe in pp["PedidoProdutoEstoque"]:
            for ppee in ppe["PedidoProdutoEstoqueEmpresa"]:
                x.append(
                    {
                        "CodigoProdutoTamanhoGrupo": pp["Produto"][
                            "ProdutoTamanhoGrupo"
                        ]["CodigoProdutoTamanhoGrupo"],
                        "NomeProdutoTamanhoGrupo": pp["Produto"]["ProdutoTamanhoGrupo"][
                            "NomeProdutoTamanhoGrupo"
                        ],
                        "CodigoProduto": ppe["ProdutoEstoque"]["CodigoProduto"],
                        "CodigoProdutoCor": ppe["ProdutoEstoque"]["ProdutoCor"]
                        and ppe["ProdutoEstoque"]["ProdutoCor"]["CodigoProdutoCor"],
                        "CodigoEmpresa": ppee["CodigoEmpresa"],
                        "CodigoProdutoTamanho": ppe["ProdutoEstoque"]["ProdutoTamanho"][
                            "CodigoProdutoTamanho"
                        ],
                        "NomeProdutoTamanho": ppe["ProdutoEstoque"]["ProdutoTamanho"][
                            "NomeProdutoTamanho"
                        ],
                        "Quantidade": ppee["Quantidade"],
                    }
                )

    key_fn = lambda k: (
        k["CodigoProdutoTamanhoGrupo"],
        k["CodigoProduto"],
        k["CodigoProdutoCor"],
        k["CodigoEmpresa"],
    )

    x = sorted(
        x,
        key=key_fn,
    )

    grades = []
    for i, v in groupby(x, key_fn):
        y = [
            (
                t["CodigoProdutoTamanhoGrupo"],
                t["NomeProdutoTamanhoGrupo"],
                t["CodigoProdutoTamanho"],
                t["NomeProdutoTamanho"],
                t["Quantidade"],
            )
            for t in v
        ]
        grades += [tuple(y)]

    grades = list([g for g in set(grades)])

    result = []
    for i, v in groupby(x, lambda k: k["CodigoProdutoTamanhoGrupo"]):
        result.append(
            {
                "CodigoProdutoTamanhoGrupo": i,
                "NomeProdutoTamanhoGrupo": list(v)[0]["NomeProdutoTamanhoGrupo"],
                "Grades": [
                    [(h[2], h[3], h[4]) for h in g] for g in grades if g[0][0] == i
                ],
            }
        )

    return result


def get_grade_empresa(pedido_produto, codigo_cor, codigo_empresa):
    grade = tuple(
        [
            tuple(
                chain(
                    *[
                        (
                            ppe["ProdutoEstoque"]["ProdutoTamanho"][
                                "CodigoProdutoTamanho"
                            ],
                            ppe["ProdutoEstoque"]["ProdutoTamanho"][
                                "NomeProdutoTamanho"
                            ],
                            ppee["Quantidade"],
                        )
                        for ppee in ppe["PedidoProdutoEstoqueEmpresa"]
                        if ppee["CodigoEmpresa"] == codigo_empresa
                    ]
                )
            )
            for ppe in pedido_produto["PedidoProdutoEstoque"]
            if (not codigo_cor and not ppe["ProdutoEstoque"]["ProdutoCor"])
            or ppe["ProdutoEstoque"]["ProdutoCor"]["CodigoProdutoCor"] == codigo_cor
        ]
    )
    return {
        "CodigoProdutoTamanhoGrupo": pedido_produto["Produto"][
            "CodigoProdutoTamanhoGrupo"
        ],
        "Grade": grade,
    }


def get_letra_grade(grades, grade):
    filter_grades = list(
        filter(
            lambda d: d["CodigoProdutoTamanhoGrupo"]
            == grade["CodigoProdutoTamanhoGrupo"],
            grades,
        )
    )[0]["Grades"]
    try:
        return [k for k in filter_grades.keys() if filter_grades[k] == grade["Grade"]][0]
    except:
        return None
