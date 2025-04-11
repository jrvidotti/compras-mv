from collections import defaultdict
import copy
import json
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import xlsxwriter
import io

try:
    from apps.ComprasMV.server_code.tagone import tagone_get
    from apps.ComprasMV.client_code.utils.pedido.export_distribuicao import (
        pedido_distribuicao_to_workbook,
    )
except:
    from ..tagone import tagone_get
    from ..utils.pedido.export_distribuicao import pedido_distribuicao_to_workbook


@anvil.server.callable
def export_pedido_distribuicao(codigo_pedido=int):
    pedido_raw = get_pedido_by_codigo(codigo_pedido)
    pedido = get_pedido_arvore_produtos(pedido_raw)
    content = io.BytesIO()
    workbook = xlsxwriter.Workbook(content)
    pedido_distribuicao_to_workbook(pedido, workbook)
    content.seek(0, 0)
    return anvil.BlobMedia(
        content=content.read(),
        content_type="application/vnd.ms-excel",
        name=f"pedido-{codigo_pedido}-distribuicao.xlsx",
    )


def get_pedido_by_codigo(codigo_pedido):
    codigo_pedido = int(codigo_pedido)
    url = f"""/Pedido
        ?$expand=Pessoa($select=NomePessoa,CpfCnpj),Comprador($select=NomePessoa)
        ,PedidoProduto(
            $orderby=Produto/Marca/NomeMarca,Produto/Classificacao/NomeClassificacao,Produto/Grupo/NomeGrupo,ValorProduto,Produto/ReferenciaFabricante;
            $select=CodigoPedidoProduto,ValorProduto,ValorVenda;
            $expand=Produto(
                $select=CodigoProduto,ReferenciaFabricante,CorFornecedor,Complemento,Anotacao;
                $expand=Departamento($select=CodigoDepartamento,NomeDepartamento),
                Classificacao($select=CodigoClassificacao,NomeClassificacao),
                Grupo($select=CodigoGrupo,NomeGrupo),
                Modelo($select=CodigoModelo,NomeModelo),
                Material($select=CodigoMaterial,NomeMaterial),
                Marca($select=CodigoMarca,NomeMarca),
                Referencias($select=ReferenciaProduto),
                ProdutoEstoque(
                    $select=CodigoProdutoEstoque,CodigoProdutoCor,CodigoProdutoTamanho,ProdutoTamanho,ProdutoCor;
                    $filter=Situacao eq true;
                    $expand=ProdutoTamanho($select=NomeProdutoTamanho,Ordem),
                    ProdutoCor($select=NomeProdutoCor)
                ),
                Anexo($filter=Padrao eq true)
            ),
            PedidoProdutoEstoque(
                $select=CodigoProdutoEstoque,PedidoProdutoEstoqueEmpresa;
                $expand=PedidoProdutoEstoqueEmpresa($select=CodigoEmpresa,Quantidade)
            )
        )
        &$select=CodigoPedido,NumeroPedido,CodigoEmpresas,DataPedido,DataPrevisao,Observacao,ObservacaoFinanceira,DescontoProduto,DescontoFinanceiro,Parcelamento
        &$filter=CodigoPedido eq {codigo_pedido}"""
    # print(url)
    pedidos = tagone_get(url=url)
    # print(pedidos)
    if len(pedidos) == 0:
        raise Exception(f"Pedido {codigo_pedido} não encontrado")
    return pedidos[0]


def get_pedido_arvore_produtos(pedido):
    """Retorna um pedido com uma estrutura customizada de árvore de produtos

    Parameters:
    pedido (dict): Pedido como retornado pela API do TagOne (get_pedido_by_codigo)

    Returns:
    dict: Pedido com uma estrutura customizada de árvore de produtos. Exemplo:
        {
            ### Dados do pedido ###
            "NumeroPedido": null,
            "Parcelamento": "67",
            "DescontoProduto": "",
            "DataPrevisao": "2023-07-20T00:00:00Z",
            "ObservacaoFinanceira": null,
            "Observacao": null,
            "Pessoa": {
                "NomePessoa": "GRENDENE S.A. - MATRIZ",
                "CpfCnpj": "89.850.341/0001-60"
            },
            "Comprador": {
                "NomePessoa": "JUNIOR CEZAR VIDOTTI"
            },
            "DataPedido": "2023-04-05T00:00:00Z",
            "Empresas": [1, 2, 3],
            "CodigoPedido": 21375,
            "DescontoFinanceiro": ""
            "PedidoProduto": {
                ######## Marca ########
                "RIDER": {
                    ####### Classificação ########
                    "MASC - AD": {
                        ######## Departamento ########
                        "CALCADOS - CHINELO": {
                            ######## GrupoModeloMaterial
                            "CHINELO DEDO BOR": {
                                ######## ReferenciaCor ########
                                "32199": {
                                    ### Dados do produto ###
                                    "CodigoProduto": 32199,
                                    "GrupoModeloMaterial": "CHINELO DEDO BOR",
                                    "ReferenciaFabricante": "32199",
                                    "Referencias": "FEEL URBAN",
                                    "Complemento": "MASC AD",
                                    "Anotacao": "",
                                    "Anexo": {
                                        "Url": "https://tagone.blob.core.windows.net/anexos/32199/32199.jpg",
                                        "Thumb": "https://tagone.blob.core.windows.net/anexos/32199/32199_thumb.jpg"
                                    },
                                    "ValorProduto": 19.99,
                                    "ValorVenda": 19.99,
                                    "Departamento": {
                                        "CodigoDepartamento": 1,
                                        "NomeDepartamento": "CALCADOS - CHINELO"
                                    },
                                    "Classificacao": {
                                        "CodigoClassificacao": 1,
                                        "NomeClassificacao": "MASC - AD"
                                    },
                                    "Grupo": {
                                        "CodigoGrupo": 1,
                                        "NomeGrupo": "CHINELO"
                                    },
                                    "Modelo": {
                                        "CodigoModelo": 1,
                                        "NomeModelo": "DEDO"
                                    },
                                    "Material": {
                                        "CodigoMaterial": 1,
                                        "NomeMaterial": "BOR"
                                    },
                                    "Marca": {
                                        "CodigoMarca": 1,
                                        "NomeMarca": "RIDER"
                                    },
                                    "ProdutoEstoque": {
                                        "PRETO": {
                                            "33/4": {
                                                "CodigoProdutoEstoque": 32199,
                                                "CodigoProdutoCor": 1,
                                                "CodigoProdutoTamanho": 1,
                                                "ProdutoTamanho": {
                                                    "NomeProdutoTamanho": "33/4",
                                                    "Ordem": 1
                                                },
                                                "ProdutoCor": {
                                                    "NomeProdutoCor": "PRETO"
                                                },
                                            }
                                        }
                                    }
                                    "Grades": [
                                        {
                                            "NomeGrade": "",
                                            "NomeProdutoCor": "PRETO",
                                            "TamanhoQtdeUn": {
                                                "33/4": 0
                                            }
                                            "EmpresaQtdeGrades": {
                                                "1": 0
                                            }
                                        }
                                    ]
                                }
                            }
                        }
                    }
                }
            }
        }

    """
    pedido_info = app_tables.pedido_info.search(
        tables.order_by("data_criacao", ascending=False),
        codigo_pedido=pedido["CodigoPedido"],
    )
    if len(pedido_info):
        extra_info = pedido_info[0]["extra_info"]
    else:
        extra_info = []

    def get_obs_produto(codigo_produto, codigo_pedido_produto):
        info = [
            i
            for i in extra_info
            if i["CodigoProduto"] == codigo_produto
            and i["CodigoPedidoProduto"] == codigo_pedido_produto
        ]
        return info[0]["ObsProduto"] if len(info) else ""

    arvore = defaultdict(
        lambda: defaultdict(
            lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        )
    )
    qt_tamanhos = 0

    if not len(pedido["PedidoProduto"]):
        raise Exception("Pedido não possui produtos")

    if not pedido["CodigoEmpresas"].strip():
        raise Exception("Pedido não possui empresas")

    empresas = [
        int(e) for e in pedido["CodigoEmpresas"].split(";") if bool(e) and e.isdigit()
    ]

    for item in pedido["PedidoProduto"]:
        marca = item["Produto"]["Marca"]["NomeMarca"]
        classificacao = item["Produto"]["Classificacao"]["NomeClassificacao"]
        departamento = item["Produto"]["Departamento"]["NomeDepartamento"]
        grupo_modelo_material = get_grupo_modelo_material(item)
        cor_fornecedor = (' ' + item["Produto"]["CorFornecedor"]) if item["Produto"]["CorFornecedor"] else ""
        referencia_fabricante = item["Produto"]["ReferenciaFabricante"] + cor_fornecedor
        arvore_item = get_arvore_produto(item, empresas)

        obs_produto = get_obs_produto(
            item["Produto"]["CodigoProduto"], item["CodigoPedidoProduto"]
        )
        for g in arvore_item["Grades"]:
            g["NomeGrade"] = obs_produto

        arvore_item_atual = arvore[marca][classificacao][departamento][
            grupo_modelo_material
        ][referencia_fabricante]
        
        if arvore_item_atual:
            arvore_item_atual["Grades"] = (
                arvore_item_atual["Grades"] + arvore_item["Grades"]
            )
        else:
            arvore[marca][classificacao][departamento][grupo_modelo_material][
                referencia_fabricante
            ] = arvore_item
            for tamanhos in arvore_item["ProdutoEstoque"].values():
                qt_tamanhos = max(qt_tamanhos, len(tamanhos))
    pedido["PedidoProduto"] = arvore
    pedido["Empresas"] = empresas
    del pedido["CodigoEmpresas"]
    pedido["QtdeTamanhos"] = qt_tamanhos
    # exit()
    return pedido


def pedido_arvore_empresas(pedido):
    pedido2 = copy.deepcopy(pedido)
    pp = pedido["PedidoProduto"]
    arvore = defaultdict(
        lambda: defaultdict(
            lambda: defaultdict(
                lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
            )
        )
    )
    for empresa in pedido["Empresas"]:
        for marca, marca_classificacoes in pp.items():
            for (
                classificacao,
                classificacao_departamentos,
            ) in marca_classificacoes.items():
                for (
                    departamento,
                    departamento_grupos,
                ) in classificacao_departamentos.items():
                    for grupo, grupo_produtos in departamento_grupos.items():
                        for referencia, produto in grupo_produtos.items():
                            for grade in produto["Grades"]:
                                for empresa_grade, qtd in grade[
                                    "EmpresaQtdeGrades"
                                ].items():
                                    if empresa_grade == empresa:
                                        grupo2 = arvore[empresa][marca][classificacao][
                                            departamento
                                        ][grupo]
                                        if not len(grupo2[referencia].keys()):
                                            grupo2[referencia] = copy.deepcopy(produto)
                                            grupo2[referencia]["Grades"] = []
                                        grade2 = copy.deepcopy(grade)
                                        grade2["EmpresaQtdeGrades"] = {empresa: qtd}
                                        grupo2[referencia]["Grades"].append(grade2)
    pedido2["PedidoProdutoEmpresa"] = arvore
    return pedido2


def get_grupo_modelo_material(item):
    grupo = item["Produto"]["Grupo"]["NomeGrupo"]
    modelo = (
        item["Produto"]["Modelo"]["NomeModelo"] if item["Produto"]["Modelo"] else ""
    )
    material = (
        item["Produto"]["Material"]["NomeMaterial"]
        if item["Produto"]["Material"]
        else ""
    )
    grupo_modelo_material = f"{grupo} {modelo} {material}".strip()
    return grupo_modelo_material


def get_arvore_produto(item, empresas):
    arvore_pe = defaultdict(lambda: defaultdict(dict))
    cores_empresas_grade = defaultdict(lambda: defaultdict(int))
    for pe in sorted(
        item["Produto"]["ProdutoEstoque"],
        key=lambda d: (d["ProdutoTamanho"]["Ordem"], d["CodigoProdutoTamanho"]),
    ):
        cor = pe["ProdutoCor"]["NomeProdutoCor"] if pe["ProdutoCor"] else ""
        tamanho = (
            pe["ProdutoTamanho"]["NomeProdutoTamanho"] if pe["ProdutoTamanho"] else ""
        )

        # for empresa in empresas:
        for ppe in item["PedidoProdutoEstoque"]:
            # init grade for empresa and tamanho
            # grades[empresa][pe["ProdutoTamanho"]["NomeProdutoTamanho"]]
            if ppe["CodigoProdutoEstoque"] == pe["CodigoProdutoEstoque"]:
                for ppee in ppe["PedidoProdutoEstoqueEmpresa"]:
                    # if ppee["CodigoEmpresa"] == empresa:
                    cores_empresas_grade[(cor, ppee["CodigoEmpresa"])][
                        pe["ProdutoTamanho"]["NomeProdutoTamanho"]
                    ] = ppee["Quantidade"]
        arvore_pe[cor][tamanho] = pe

    # tuple (cor, grade, empresa)
    grades = []
    for k, v in cores_empresas_grade.items():
        if sum(v.values()) != 0:
            # adiciona tamanhos que não existem no pedido, mas existem no produto estoque
            tamanho_qt = {tamanho: 0 for tamanho in arvore_pe[k[0]].keys()}
            tamanho_qt = {**tamanho_qt, **v}
            grades.append((k[0], tuple(tamanho_qt.items()), k[1]))
    # unique tuples (cor, grade)
    tipos_grade = list(set([(g[0], g[1]) for g in grades]))
    # dict {tipo_grade: [empresa]}
    tipos_grade_empresas = {
        t: [g[2] for g in grades if (g[0], g[1]) == t] for t in tipos_grade
    }
    item["Produto"]["ProdutoEstoque"] = arvore_pe
    item["Produto"]["Grades"] = []
    for tg in tipos_grade_empresas.keys():
        item["Produto"]["Grades"].append(
            {
                "NomeGrade": "",
                "NomeProdutoCor": tg[0],
                "TamanhoQtdeUn": dict(tg[1]),
                "EmpresaQtdeGrades": {e: 1 for e in tipos_grade_empresas[tg]},
            }
        )
    item["Produto"]["GrupoModeloMaterial"] = get_grupo_modelo_material(item)
    item["Produto"]["Referencias"] = "; ".join(
        [r["ReferenciaProduto"] for r in item["Produto"]["Referencias"]]
    )
    item["Produto"]["ValorProduto"] = item["ValorProduto"]
    item["Produto"]["ValorVenda"] = item["ValorVenda"]
    item["Produto"]["Anexo"] = (
        {
            "Url": item["Produto"]["Anexo"][0]["Url"],
            "Thumb": item["Produto"]["Anexo"][0]["Thumb"],
        }
        if item["Produto"]["Anexo"] and len(item["Produto"]["Anexo"])
        else {"Url": None, "Thumb": None}
    )
    return item["Produto"]
