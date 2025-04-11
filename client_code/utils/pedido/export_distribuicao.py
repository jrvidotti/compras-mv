import anvil.server
from collections import defaultdict
from datetime import date
import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell, xl_col_to_name
from ..pedido import consts
import json

formats = {
    "emphasis": {
        "align": "center",
        "valign": "vcenter",
        "border": 1,
        "bg_color": "#DCE6F1",
        "font_color": "black",
        "shrink": True,
        "locked": True,
    },
    "title": {
        "align": "center",
        "valign": "vcenter",
        "border": 1,
        "font_color": "white",
        "shrink": True,
        "locked": True,
    },
    "unlocked": {
        "align": "center",
        "valign": "vcenter",
        "border": 1,
        "shrink": True,
        "locked": False,
    },
    "locked": {
        "align": "center",
        "valign": "vcenter",
        "bg_color": "#CCCCCC",
        "border": 1,
        "shrink": True,
        "locked": True,
    },
}
formats["emphasis_date"] = {**formats["emphasis"], "num_format": "dd/mm/yyyy"}
formats["emphasis_int"] = {**formats["emphasis"], "num_format": 3}
formats["emphasis_decimal"] = {**formats["emphasis"], "num_format": 4}
formats["image"] = {**formats["unlocked"], "locked": True}
formats["unlocked_decimal"] = {**formats["unlocked"], "num_format": 4}


def number_str_to_list(lst):
    return [float(d.replace(",", ".")) for d in lst.strip().split(";")] if lst else []


def calc_desconto_total(descontos: list) -> float:
    total = 1
    for d in descontos:
        total *= (100 - d) / 100
    return 100 - total * 100


def calc_prazo_medio(parcelamento: list) -> int:
    return int((sum(parcelamento) / len(parcelamento))) if len(parcelamento) else None


def pedido_distribuicao_to_workbook(pedido: dict, workbook: xlsxwriter.Workbook):
    f_title = workbook.add_format({**formats["title"], "bg_color": "#366092"})
    f_title_orange = workbook.add_format({**formats["title"], "bg_color": "#E26B0A"})
    f_emphasis = workbook.add_format(formats["emphasis"])
    f_locked = workbook.add_format(formats["locked"])
    f_unlocked = workbook.add_format(formats["unlocked"])
    f_unlocked_decimal = workbook.add_format(formats["unlocked_decimal"])
    f_image = workbook.add_format(formats["image"])
    f_emphasis_date = workbook.add_format(formats["emphasis_date"])
    f_emphasis_int = workbook.add_format(formats["emphasis_int"])
    f_emphasis_decimal = workbook.add_format(formats["emphasis_decimal"])

    worksheet = workbook.add_worksheet()
    write_rng = worksheet.merge_range
    write = worksheet.write
    next_param_col = 0

    def add_param(name, value):
        nonlocal next_param_col
        write(0, next_param_col, name)
        write(1, next_param_col, value)
        next_param_col += 1

    worksheet.set_paper(9)  # A4
    worksheet.fit_to_pages(1, 0)
    worksheet.set_landscape()
    worksheet.set_margins(0.3, 0.3, 0.3, 0.3)
    data_pedido = (
        date.fromisoformat(pedido["DataPedido"].split("T")[0])
        if pedido["DataPedido"]
        else None
    )
    data_previsao = (
        date.fromisoformat(pedido["DataPrevisao"].split("T")[0])
        if pedido["DataPrevisao"]
        else None
    )

    desc_produto = number_str_to_list(pedido["DescontoProduto"])
    desc_produto_total = calc_desconto_total(desc_produto)
    desc_produto_str = "+".join([str(d) for d in desc_produto]).replace(".", ",")

    desc_financeiro = number_str_to_list(pedido["DescontoFinanceiro"])
    desc_financeiro_total = calc_desconto_total(desc_financeiro)
    desc_financeiro_str = "+".join([str(d) for d in desc_financeiro]).replace(".", ",")

    parcelamento = number_str_to_list(pedido["Parcelamento"])
    prazo_medio = calc_prazo_medio(parcelamento)
    parcelamento_str = "/".join([str(int(d)) for d in parcelamento])

    row = 2
    write_rng(row, 0, row, 1, consts.cabecalho_codigo_pedido, f_title)
    write_rng(row, 2, row, 4, pedido["CodigoPedido"], f_unlocked)
    add_param("codigo_pedido", f"={xl_rowcol_to_cell(row, 2)}")
    write_rng(row, 5, row, 6, "NumeroPedido", f_title)
    write_rng(row, 7, row, 9, pedido["NumeroPedido"], f_emphasis)
    row += 1
    write_rng(row, 0, row, 1, "DataPedido", f_title)
    write_rng(row, 2, row, 4, data_pedido, f_emphasis_date)
    write_rng(row, 5, row, 6, "DataPrevisao", f_title)
    write_rng(row, 7, row, 9, data_previsao, f_emphasis_date)
    row += 1
    write_rng(row, 0, row, 1, "Fornecedor", f_title)
    write_rng(row, 2, row, 4, pedido["Pessoa"]["NomePessoa"], f_emphasis)
    write_rng(row, 5, row, 6, "CNPJ", f_title)
    write_rng(row, 7, row, 9, pedido["Pessoa"]["CpfCnpj"], f_emphasis)
    row += 1
    write_rng(row, 0, row, 1, consts.cabecalho_desconto, f_title)
    write_rng(row, 2, row, 3, desc_produto_str, f_emphasis)

    cell_desc_produto_total = xl_rowcol_to_cell(row, 4, True, True)
    write(row, 4, desc_produto_total, f_emphasis_decimal)
    write_rng(row, 5, row, 6, "Desc. Financeiro", f_title)
    write_rng(row, 7, row, 8, desc_financeiro_str, f_emphasis)
    write(row, 9, desc_financeiro_total, f_emphasis_decimal)
    row += 1
    write_rng(row, 0, row, 1, "Parcelamento", f_title)
    write_rng(row, 2, row, 3, parcelamento_str, f_emphasis)

    write(row, 4, prazo_medio, f_emphasis_int)
    write_rng(row, 5, row, 6, "Comprador", f_title)
    write_rng(row, 7, row, 9, pedido["Comprador"]["NomePessoa"], f_emphasis)
    row += 1
    write_rng(row, 0, row + 1, 1, consts.cabecalho_obs, f_title)
    write_rng(row, 2, row + 1, 9, pedido["Observacao"], f_unlocked)
    add_param("obs", f"={xl_rowcol_to_cell(row, 2)}")
    row += 2
    write_rng(row, 0, row + 1, 1, consts.cabecalho_obs_financ, f_title)
    write_rng(row, 2, row + 1, 9, pedido["ObservacaoFinanceira"], f_unlocked)
    add_param("obs_financ", f"={xl_rowcol_to_cell(row, 2)}")
    row += 2

    row_inicio = row + 1
    qt_col_inicial = 8
    qt_tamanhos = pedido["QtdeTamanhos"]
    empresas = pedido["Empresas"]
    qt_empresas = len(empresas)
    col_total_empresa = qt_col_inicial + qt_tamanhos + 1 + qt_empresas + 1
    col_metadata = col_total_empresa + 3

    def insere_totais_empresa(row, col, row_soma_ini, row_soma_fim):
        col_qtde = col_metadata + 1 + qt_tamanhos

        for i, empresa in enumerate(empresas):
            write(row, col + i, empresa, f_title)
            cell_qtde_inicio = xl_rowcol_to_cell(row_soma_ini, col_qtde + i)
            cell_qtde_final = xl_rowcol_to_cell(row_soma_fim, col_qtde + i)
            write(
                row + 1,
                col + i,
                f"=SUM({cell_qtde_inicio}:{cell_qtde_final})",
                f_emphasis_int,
            )
            cell_valor_inicio = xl_rowcol_to_cell(
                row_soma_ini, col_qtde + i + qt_empresas
            )
            cell_valor_final = xl_rowcol_to_cell(
                row_soma_fim, col_qtde + i + qt_empresas
            )
            write(
                row + 2,
                col + i,
                f"=SUM({cell_valor_inicio}:{cell_valor_final})",
                f_emphasis_int,
            )

        write(row, col_total_empresa + 1, consts.produto_tot, f_title)
        # qtde total do grupo
        cell_total_qt_ini = xl_rowcol_to_cell(row + 1, col)
        cell_total_qt_fim = xl_rowcol_to_cell(row + 1, col + qt_empresas)
        write(
            row + 1,
            col_total_empresa + 1,
            f"=SUM({cell_total_qt_ini}:{cell_total_qt_fim})",
            f_emphasis_int,
        )
        write(row + 1, col_total_empresa + 2, consts.produto_qt_tot, f_title)
        # valor total do grupo
        cell_total_valor_ini = xl_rowcol_to_cell(row + 2, col)
        cell_total_valor_fim = xl_rowcol_to_cell(row + 2, col + qt_empresas)
        write(
            row + 2,
            col_total_empresa + 1,
            f"=SUM({cell_total_valor_ini}:{cell_total_valor_fim})",
            f_emphasis_decimal,
        )
        write(row + 2, col_total_empresa + 2, consts.produto_vlr_tot, f_title)

    pp = pedido["PedidoProduto"]

    for marca, marca_classificacoes in pp.items():
        for classificacao, classificacao_departamentos in marca_classificacoes.items():
            for (
                departamento,
                departamento_grupos,
            ) in classificacao_departamentos.items():
                for grupo, grupo_produtos in departamento_grupos.items():
                    row += 2
                    row_inicio_grupo = row
                    write_rng(row, 0, row, 1, consts.produto_marca, f_title_orange)
                    write_rng(row, 2, row, 4, marca, f_emphasis)
                    write_rng(
                        row, 5, row, 6, consts.produto_classificacao, f_title_orange
                    )
                    write_rng(row, 7, row, 9, classificacao, f_emphasis)
                    row += 1
                    write_rng(
                        row, 0, row, 1, consts.produto_departamento, f_title_orange
                    )
                    write_rng(row, 2, row, 4, departamento, f_emphasis)
                    write_rng(row, 5, row, 6, consts.produto_grupo_mm, f_title_orange)
                    write_rng(row, 7, row, 9, grupo, f_emphasis)
                    row += 2
                    for referencia, produto in grupo_produtos.items():
                        # print(f"referencia: {referencia} {produto["ReferenciaFabricante"]} {produto["CorFornecedor"]}")
                        for cor, tamanhos in produto["ProdutoEstoque"].items():
                            #print(f"cor, tamanhos: {cor}, {tamanhos}")
                            # row += 1
                            write(row, 3, consts.produto_produto, f_title)
                            write_rng(row, 4, row, 5, produto["ReferenciaFabricante"], f_emphasis)
                            write_rng(
                                row, 6, row, 7, produto["CorFornecedor"], f_emphasis
                            )
                            write(row + 1, 3, consts.produto_complemento, f_title)
                            write_rng(
                                row + 1,
                                4,
                                row + 1,
                                7,                                
                                (str(produto["Referencias"] or '') + '  ' + str(produto["Complemento"] or '')).strip(),
                                f_emphasis,
                            )
                            write(row + 2, 3, consts.produto_codigo, f_title)
                            write_rng(row + 2, 4, row + 2, 5, None, f_emphasis)
                            worksheet.write_url(
                                row + 2,
                                4,
                                f'https://modaverao.tagone.com.br/#/produto/{produto["CodigoProduto"]}',
                                f_emphasis,
                                str(produto["CodigoProduto"]),
                            )
                            write_rng(row + 2, 6, row + 2, 7, cor, f_emphasis)
                            write(row + 3, 3, consts.produto_valor, f_title)
                            cell_custo_bruto = xl_rowcol_to_cell(row + 3, 4)
                            write(
                                row + 3,
                                4,
                                f'={produto["ValorProduto"]}/(1-{cell_desc_produto_total}/100)',
                                f_unlocked_decimal,
                            )
                            cell_custo = xl_rowcol_to_cell(row + 3, 5)
                            write(
                                row + 3,
                                5,
                                f"={cell_custo_bruto}*(1-{cell_desc_produto_total}/100)",
                                f_emphasis_decimal,
                            )
                            cell_preco = xl_rowcol_to_cell(row + 3, 6)
                            write(row + 3, 6, produto["ValorVenda"], f_unlocked_decimal)
                            write(
                                row + 3,
                                7,
                                f"={cell_preco}/{cell_custo}",
                                f_emphasis_decimal,
                            )
                            write(row + 4, 3, "Obs.", f_title)
                            write_rng(
                                row + 4, 4, row + 4, 7, produto["Anotacao"], f_unlocked
                            )
                            write_rng(
                                row,
                                0,
                                row + 4,
                                2,
                                (
                                    f'=_xlfn.IMAGE("{produto["Anexo"]["Url"]}")'
                                    if produto["Anexo"]["Url"]
                                    else None
                                ),
                                f_image,
                            )
                            write(row, 8, consts.produto_grade, f_title)

                            for i, (tamanho, produto_estoque) in enumerate(
                                tamanhos.items()
                            ):
                                write(row, 9 + i, tamanho, f_title)
                                write(
                                    row,
                                    col_metadata + 1 + i,
                                    produto_estoque["CodigoProdutoEstoque"],
                                )
                            for i in range(i + 1, qt_tamanhos):
                                write(row, 9 + i, None, f_title)
                            write(row, 9 + i + 1, consts.produto_qt_1, f_title)
                            for i, empresa in enumerate(pedido["Empresas"]):
                                write(row, 9 + qt_tamanhos + 1 + i, empresa, f_title)

                            write(row, col_total_empresa, consts.produto_qt_2, f_title)
                            write(
                                row, col_total_empresa + 1, consts.produto_tot, f_title
                            )
                            write(
                                row + 1,
                                col_total_empresa + 2,
                                consts.produto_qt_tot,
                                f_title,
                            )
                            write(
                                row + 2,
                                col_total_empresa + 2,
                                consts.produto_vlr_tot,
                                f_title,
                            )

                            write(row, col_metadata, produto["CodigoProduto"])
                            row += 1

                            def write_grade(row, grade):
                                write(
                                    row, qt_col_inicial, grade["NomeGrade"], f_unlocked
                                )
                                j = -1
                                if grade["TamanhoQtdeUn"]:
                                    for j, qtd in enumerate(
                                        grade["TamanhoQtdeUn"].values()
                                    ):
                                        write(
                                            row, qt_col_inicial + 1 + j, qtd, f_unlocked
                                        )
                                else:
                                    for j, _ in enumerate(
                                        produto["ProdutoEstoque"][cor]
                                    ):
                                        write(
                                            row,
                                            qt_col_inicial + 1 + j,
                                            None,
                                            f_unlocked,
                                        )
                                for j in range(j + 1, qt_tamanhos):
                                    write(row, qt_col_inicial + 1 + j, None, f_locked)

                                write(
                                    row,
                                    qt_col_inicial + qt_tamanhos + 1,
                                    f"=SUM({xl_rowcol_to_cell(row, qt_col_inicial + 1)}:{xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos)})",
                                    f_emphasis,
                                )
                                for j, empresa in enumerate(pedido["Empresas"]):
                                    write(
                                        row,
                                        qt_col_inicial + qt_tamanhos + 2 + j,
                                        (
                                            grade["EmpresaQtdeGrades"][empresa]
                                            if grade["EmpresaQtdeGrades"]
                                            and empresa in grade["EmpresaQtdeGrades"]
                                            else None
                                        ),
                                        f_unlocked,
                                    )
                                write(
                                    row,
                                    qt_col_inicial + qt_tamanhos + qt_empresas + 2,
                                    f"={xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos + 1)}*SUM({xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos + 2)}:{xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos + qt_empresas + 1)})",
                                    f_emphasis_int,
                                )

                                # adiciona colunas escondidas de calculo de quantidade e valor por loja
                                for i, empresa in enumerate(pedido["Empresas"]):
                                    cell_qtde_total_grade = xl_rowcol_to_cell(
                                        row, qt_col_inicial + qt_tamanhos + 1
                                    )
                                    cell_qtde_grades_loja = xl_rowcol_to_cell(
                                        row, qt_col_inicial + qt_tamanhos + 2 + i
                                    )
                                    # adiciona total qtde
                                    write(
                                        row,
                                        col_metadata + 1 + qt_tamanhos + i,
                                        f"={cell_qtde_total_grade}*{cell_qtde_grades_loja}",
                                    )
                                    # adiciona total valor
                                    write(
                                        row,
                                        col_metadata
                                        + 1
                                        + qt_tamanhos
                                        + i
                                        + qt_empresas,
                                        f"={cell_qtde_total_grade}*{cell_qtde_grades_loja}*{cell_custo}",
                                    )

                            i = -1
                            for i, grade in enumerate(produto["Grades"]):
                                write_grade(row + i, grade)

                            if i + 1 < 4:
                                for i in range(i + 1, 4):
                                    write_grade(row + i, defaultdict(lambda: None))
                                add_row = 4
                            else:
                                add_row = i + 1

                            # total qtde e valor do produto
                            cell_prod_qt_ini = xl_rowcol_to_cell(row, col_total_empresa)
                            cell_prod_qt_fim = xl_rowcol_to_cell(
                                row + add_row - 1, col_total_empresa
                            )
                            write(
                                row,
                                col_total_empresa + 1,
                                f"=SUM({cell_prod_qt_ini}:{cell_prod_qt_fim})",
                                f_emphasis_int,
                            )
                            write(
                                row + 1,
                                col_total_empresa + 1,
                                f"=SUM({cell_prod_qt_ini}:{cell_prod_qt_fim})*{cell_custo}",
                                f_emphasis_decimal,
                            )

                            row += add_row

                    insere_totais_empresa(
                        row=row_inicio_grupo - 1,
                        col=qt_col_inicial + qt_tamanhos + 2,
                        row_soma_ini=row_inicio_grupo + 3,
                        row_soma_fim=row - 1,
                    )

    row_total = 4
    insere_totais_empresa(
        row=row_total,
        col=9 + qt_tamanhos + 1,
        row_soma_ini=row_inicio,
        row_soma_fim=row - 1,
    )

    add_param("produto_col", 3 + 1)
    add_param("custo_bruto_desloc", 1)
    add_param("custo_liquido_desloc", 2)
    add_param("preco_desloc", 3)
    c = qt_col_inicial + 2
    add_param("grade_ini_col", c)
    c += qt_tamanhos - 1
    add_param("grade_fim_col", c)
    c += 2
    add_param("empresas_ini_col", c)
    c += qt_empresas - 1
    add_param("empresas_fim_col", c)
    c += 4
    add_param("codigo_produto_col", c)
    c += 1
    add_param("codigo_sku_ini_col", c)
    c += qt_tamanhos - 1
    add_param("codigo_sku_fim_col", c)

    worksheet.set_row(0, None, None, {"hidden": True})
    worksheet.set_row(1, None, None, {"hidden": True})

    worksheet.set_column(
        qt_col_inicial + 1, qt_col_inicial + qt_tamanhos + 2 + qt_empresas, 4
    )
    worksheet.set_column(col_metadata - 2, col_metadata - 2, 8)
    worksheet.set_column(col_metadata - 1, col_metadata - 1, 4)

    col_qt_total_linha = qt_col_inicial + qt_tamanhos + qt_empresas + 2
    worksheet.set_column(
        col_qt_total_linha, col_qt_total_linha, None, None, {"hidden": True}
    )

    cols_metadata = (
        xl_col_to_name(col_metadata)
        + ":"
        + xl_col_to_name(col_metadata + qt_tamanhos + qt_empresas * 2)
    )
    worksheet.set_column(cols_metadata, None, None, {"hidden": True})

    worksheet.protect()
    workbook.close()
    return workbook
