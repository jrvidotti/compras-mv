import anvil.server
from collections import defaultdict
import json
import openpyxl
from ..pedido import consts


class AttributeDict(dict):
    __getattr__ = dict.__getitem__
    __setattr__ = dict.__setitem__
    __delattr__ = dict.__delitem__


def get_pedido_payload_from_distribuicao(workbook):
    sheet = workbook.active

    keys = [cell.value for cell in sheet[1]]
    values = [cell.value for cell in sheet[2]]
    params = AttributeDict({str(key): values[i] for i, key in enumerate(keys) if key is not None})

    codigo_produto = None
    produto_data = None
    data = {}
    for rn in range(3, sheet.max_row + 1):
        row = sheet[rn]
        row_type = row[params.produto_col - 1].value
        if row_type is not None:
            if row_type == consts.produto_produto:
                if produto_data and len(produto_data["GradeQtd"]) > 0:
                    data[codigo_produto] = produto_data
                    codigo_produto = None
                codigo_produto = row[params.codigo_produto_col - 1].value
                produto_data = {
                    "CodigoProduto": codigo_produto,
                    "ProdutoEstoque": [
                        cell.value for cell in row[params.codigo_sku_ini_col - 1 : params.codigo_sku_fim_col]
                    ],
                    "Empresa": [cell.value for cell in row[params.empresas_ini_col - 1 : params.empresas_fim_col]],
                    "GradeQtd": [],
                    "EmpresaQtd": [],
                }
            else:
                if codigo_produto is not None:
                    grade_qtd = [
                        cell.value if (type(cell.value) == int or type(cell.value) == float) else 0
                        for cell in row[params.grade_ini_col - 1 : params.grade_fim_col]
                    ]
                    empresa_qtd = [
                        cell.value if (type(cell.value) == int or type(cell.value) == float) else 0
                        for cell in row[params.empresas_ini_col - 1 : params.empresas_fim_col]
                    ]
                    if sum(grade_qtd) != 0 and sum(empresa_qtd) != 0:
                        produto_data["GradeQtd"].append(grade_qtd)
                        produto_data["EmpresaQtd"].append(empresa_qtd)

                    if row_type == consts.produto_valor:
                        produto_data["CustoBruto"] = row[params.produto_col + params.custo_bruto_desloc - 1].value
                        produto_data["CustoLiquido"] = row[params.produto_col + params.custo_liquido_desloc - 1].value
                        produto_data["PrecoVenda"] = row[params.produto_col + params.preco_desloc - 1].value

    if produto_data and len(produto_data["GradeQtd"]) > 0 and codigo_produto is not None:
        data[codigo_produto] = produto_data

    def get_pedido_data(data):
        return {"PedidoProduto": [get_produto_pedido(produto_data) for produto_data in data.values()]}

    def get_produto_pedido(produto_data):
        return {
            "CodigoPedido": params.codigo_pedido,
            "CodigoPedidoProduto": 0,
            "CodigoProduto": produto_data["CodigoProduto"],
            "ValorProduto": produto_data["CustoLiquido"],
            "ValorVenda": produto_data["PrecoVenda"],
            "PedidoProdutoEstoque": [
                {
                    "CodigoProdutoEstoque": codigo_sku,
                    "PedidoProdutoEstoqueEmpresa": merge_grades(produto_data, codigo_sku_index),
                    "ProdutoEstoque": {"CodigoProdutoEstoque": codigo_sku},
                }
                for codigo_sku_index, codigo_sku in enumerate(produto_data["ProdutoEstoque"])
                if codigo_sku
            ],
        }

    def merge_grades(produto_data, codigo_sku_index):
        merged = defaultdict(int)
        for grade_index, grade in enumerate(produto_data["GradeQtd"]):
            qtd = grade[codigo_sku_index]
            for empresa_index, empresa in enumerate(produto_data["Empresa"]):
                merged[empresa] += qtd * produto_data["EmpresaQtd"][grade_index][empresa_index]
        return [{"CodigoEmpresa": empresa, "Quantidade": qtd} for empresa, qtd in merged.items() if empresa and qtd]

    return get_pedido_data(data)


def get_pedido_payload_from_distribuicao_obs(workbook):
    # nova funcao para gerar um pedido produto para cada linha de grade, trazendo a obs de cada grade

    sheet = workbook.active

    keys = [cell.value for cell in sheet[1]]
    values = [cell.value for cell in sheet[2]]
    params = AttributeDict({str(key): values[i] for i, key in enumerate(keys) if key is not None})

    codigo_produto = None
    produto_data = None
    data = {}

    # 1: extrai dados da planilha para um dicionario
    for rn in range(3, sheet.max_row + 1):
        row = sheet[rn]
        row_type = row[params.produto_col - 1].value
        cel_qt_subtotal = row[params.empresas_fim_col].value
        is_qt_subtotal = cel_qt_subtotal and cel_qt_subtotal != consts.produto_qt_2
        if row_type is not None or is_qt_subtotal:
            if row_type == consts.produto_produto:
                if produto_data and len(produto_data["GradeQtd"]) > 0:
                    data[codigo_produto] = produto_data
                    codigo_produto = None
                codigo_produto = row[params.codigo_produto_col - 1].value
                produto_data = {
                    "CodigoProduto": codigo_produto,
                    "ProdutoEstoque": [
                        cell.value for cell in row[params.codigo_sku_ini_col - 1 : params.codigo_sku_fim_col]
                    ],
                    "Empresa": [cell.value for cell in row[params.empresas_ini_col - 1 : params.empresas_fim_col]],
                    "ObsProduto": [],
                    "GradeQtd": [],
                    "EmpresaQtd": [],
                }
            else:
                if codigo_produto is not None:
                    print(f"codigo_produto: {codigo_produto}")
                    grade_qtd = [
                        cell.value if (type(cell.value) == int or type(cell.value) == float) else 0
                        for cell in row[params.grade_ini_col - 1 : params.grade_fim_col]
                    ]
                    empresa_qtd = [
                        cell.value if (type(cell.value) == int or type(cell.value) == float) else 0
                        for cell in row[params.empresas_ini_col - 1 : params.empresas_fim_col]
                    ]
                    grade_obs = row[params.grade_ini_col - 2].value
                    if sum(grade_qtd) != 0 and sum(empresa_qtd) != 0:
                        produto_data["ObsProduto"].append(grade_obs)
                        produto_data["GradeQtd"].append(grade_qtd)
                        produto_data["EmpresaQtd"].append(empresa_qtd)

                    if row_type == consts.produto_valor:
                        produto_data["CustoBruto"] = row[params.produto_col + params.custo_bruto_desloc - 1].value
                        produto_data["CustoLiquido"] = row[params.produto_col + params.custo_liquido_desloc - 1].value
                        produto_data["PrecoVenda"] = row[params.produto_col + params.preco_desloc - 1].value

    if produto_data and len(produto_data["GradeQtd"]) > 0 and codigo_produto is not None:
        data[codigo_produto] = produto_data

    def get_pedido_data(data):
        return {"PedidoProduto": [pedido_produto for pedido_produto in generate_produto_pedido_grades(data)]}

    def generate_produto_pedido_grades(data):
        for produto_index, produto_data in enumerate(data.values()):
            for grade_index, grade in enumerate(produto_data["GradeQtd"]):
                yield {
                    "CodigoPedido": params.codigo_pedido,
                    "CodigoPedidoProduto": 0,
                    "CodigoProduto": produto_data["CodigoProduto"],
                    "ValorProduto": produto_data["CustoLiquido"],
                    "ValorVenda": produto_data["PrecoVenda"],
                    "ObsProduto": produto_data["ObsProduto"][grade_index],
                    "PedidoProdutoEstoque": [
                        {
                            "CodigoProdutoEstoque": codigo_sku,
                            "PedidoProdutoEstoqueEmpresa": [
                                {"CodigoEmpresa": empresa, "Quantidade": qtd_empresa * grade[codigo_sku_index]}
                                for empresa, qtd_empresa in zip(
                                    produto_data["Empresa"], produto_data["EmpresaQtd"][grade_index]
                                )
                            ],
                            "ProdutoEstoque": {"CodigoProdutoEstoque": codigo_sku},
                        }
                        for codigo_sku_index, codigo_sku in enumerate(produto_data["ProdutoEstoque"])
                        if codigo_sku
                    ],
                }

    return get_pedido_data(data)
