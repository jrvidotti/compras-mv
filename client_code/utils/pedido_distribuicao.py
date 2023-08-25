from collections import defaultdict
from datetime import date
import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell, xl_col_to_name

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
}
formats["emphasis_date"] = {**formats["emphasis"], "num_format": "dd/mm/yyyy"}
formats["emphasis_int"] = {**formats["emphasis"], "num_format": 3}
formats["emphasis_decimal"] = {**formats["emphasis"], "num_format": 4}
formats["image"] = {**formats["unlocked"], "locked": True}
formats["unlocked_decimal"] = {**formats["unlocked"], "num_format": 4}


def pedido_distribuicao_to_workbook(pedido: dict, workbook: xlsxwriter.Workbook):
    f_title = workbook.add_format({**formats["title"], "bg_color": "#366092"})
    f_title_orange = workbook.add_format({**formats["title"], "bg_color": "#E26B0A"})
    f_emphasis = workbook.add_format(formats["emphasis"])
    f_unlocked = workbook.add_format(formats["unlocked"])
    f_unlocked_decimal = workbook.add_format(formats["unlocked_decimal"])
    f_image = workbook.add_format(formats["image"])
    f_emphasis_date = workbook.add_format(formats["emphasis_date"])
    f_emphasis_int = workbook.add_format(formats["emphasis_int"])
    f_emphasis_decimal = workbook.add_format(formats["emphasis_decimal"])

    def pedido_cabecalho(worksheet: xlsxwriter.Workbook.worksheet_class, row=0):
        data_pedido = date.fromisoformat(pedido["DataPedido"].split("T")[0]) if pedido["DataPedido"] else None
        data_previsao = date.fromisoformat(pedido["DataPrevisao"].split("T")[0]) if pedido["DataPrevisao"] else None
        worksheet.merge_range(row, 0, row, 1, "CodigoPedido", f_title)
        worksheet.merge_range(row, 2, row, 4, pedido["CodigoPedido"], f_emphasis)
        worksheet.merge_range(row, 5, row, 6, "NumeroPedido", f_title)
        worksheet.merge_range(row, 7, row, 9, pedido["NumeroPedido"], f_emphasis)
        row += 1
        worksheet.merge_range(row, 0, row, 1, "DataPedido", f_title)
        worksheet.merge_range(row, 2, row, 4, data_pedido, f_emphasis_date)
        worksheet.merge_range(row, 5, row, 6, "DataPrevisao", f_title)
        worksheet.merge_range(row, 7, row, 9, data_previsao, f_emphasis_date)
        row += 1
        worksheet.merge_range(row, 0, row, 1, "Fornecedor", f_title)
        worksheet.merge_range(row, 2, row, 4, pedido["Pessoa"]["NomePessoa"], f_emphasis)
        worksheet.merge_range(row, 5, row, 6, "CNPJ", f_title)
        worksheet.merge_range(row, 7, row, 9, pedido["Pessoa"]["CpfCnpj"], f_emphasis)
        row += 1
        worksheet.merge_range(row, 0, row, 1, "Desc. Produto", f_title)
        worksheet.merge_range(row, 2, row, 4, pedido["DescontoProduto"], f_emphasis)
        worksheet.merge_range(row, 5, row, 6, "Desc. Financeiro", f_title)
        worksheet.merge_range(row, 7, row, 9, pedido["DescontoFinanceiro"], f_emphasis)
        row += 1
        worksheet.merge_range(row, 0, row, 1, "Parcelamento", f_title)
        worksheet.merge_range(row, 2, row, 4, pedido["Parcelamento"], f_emphasis)
        worksheet.merge_range(row, 5, row, 6, "Comprador", f_title)
        worksheet.merge_range(row, 7, row, 9, pedido["Comprador"]["NomePessoa"], f_emphasis)
        row += 1
        worksheet.merge_range(row, 0, row + 1, 1, "Observacao", f_title)
        worksheet.merge_range(row, 2, row + 1, 9, pedido["Observacao"], f_unlocked)
        row += 2
        worksheet.merge_range(row, 0, row + 1, 1, "ObservacaoFinanceira", f_title)
        worksheet.merge_range(row, 2, row + 1, 9, pedido["ObservacaoFinanceira"], f_unlocked)
        row += 2
        return row

    def build_sheet():
        worksheet = workbook.add_worksheet()
        worksheet.set_paper(9)  # A4
        worksheet.fit_to_pages(1, 0)
        worksheet.set_landscape()
        worksheet.set_margins(0.3, 0.3, 0.3, 0.3)

        row = pedido_cabecalho(worksheet, row=0)

        qt_col_inicial = 8
        qt_tamanhos = pedido["QtdeTamanhos"]
        qt_empresas = len(pedido["Empresas"])

        pp = pedido["PedidoProduto"]
        for marca, marca_classificacoes in pp.items():
            for classificacao, classificacao_departamentos in marca_classificacoes.items():
                for departamento, departamento_grupos in classificacao_departamentos.items():
                    for grupo, grupo_produtos in departamento_grupos.items():
                        row += 1
                        worksheet.merge_range(row, 0, row, 1, "Marca", f_title_orange)
                        worksheet.merge_range(row, 2, row, 4, marca, f_emphasis)
                        worksheet.merge_range(row, 5, row, 6, "Classificação", f_title_orange)
                        worksheet.merge_range(row, 7, row, 9, classificacao, f_emphasis)
                        row += 1
                        worksheet.merge_range(row, 0, row, 1, "Departamento", f_title_orange)
                        worksheet.merge_range(row, 2, row, 4, departamento, f_emphasis)
                        worksheet.merge_range(row, 5, row, 6, "Grupo/Mod/Mat", f_title_orange)
                        worksheet.merge_range(row, 7, row, 9, grupo, f_emphasis)
                        row += 2
                        for referencia, produto in grupo_produtos.items():
                            for cor, tamanhos in produto["ProdutoEstoque"].items():
                                # row += 1
                                worksheet.write(row, 3, "Produto", f_title)
                                worksheet.merge_range(row, 4, row, 5, referencia, f_emphasis)
                                worksheet.merge_range(row, 6, row, 7, produto["Referencias"], f_emphasis)
                                worksheet.write(row + 1, 3, "Compl.", f_title)
                                worksheet.merge_range(row + 1, 4, row + 1, 7, produto["Complemento"], f_emphasis)
                                worksheet.write(row + 2, 3, "Código", f_title)
                                worksheet.merge_range(row + 2, 4, row + 2, 5, produto["CodigoProduto"], f_emphasis)
                                worksheet.merge_range(row + 2, 6, row + 2, 7, cor, f_emphasis)
                                worksheet.write(row + 3, 3, "Custo", f_title)
                                cell_custo = xl_rowcol_to_cell(row + 3, 4)
                                worksheet.write(row + 3, 4, produto["ValorProduto"], f_unlocked_decimal)
                                worksheet.write(row + 3, 5, "Preço", f_title)
                                cell_preco = xl_rowcol_to_cell(row + 3, 6)
                                worksheet.write(row + 3, 6, produto["ValorVenda"], f_unlocked_decimal)
                                worksheet.write(row + 3, 7, f"={cell_preco}/{cell_custo}", f_emphasis_decimal)
                                worksheet.write(row + 4, 3, "Obs.", f_title)
                                worksheet.merge_range(row + 4, 4, row + 4, 7, produto["Anotacao"], f_unlocked)
                                worksheet.merge_range(
                                    row, 0, row + 4, 2, f'=_xlfn.IMAGE("{produto["Anexo"]["Url"]}")', f_image
                                )
                                worksheet.write(row, 8, "Grade", f_title)

                                col_total_empresa = qt_col_inicial + qt_tamanhos + 1 + qt_empresas + 1
                                col_metadata = col_total_empresa + 3

                                for i, (tamanho, produto_estoque) in enumerate(tamanhos.items()):
                                    worksheet.write(row, 9 + i, tamanho, f_title)
                                    worksheet.write(row, col_metadata + 1 + i, produto_estoque["CodigoProdutoEstoque"])
                                for i in range(i + 1, qt_tamanhos):
                                    worksheet.write(row, 9 + i, None, f_title)
                                worksheet.write(row, 9 + i + 1, "Qt", f_title)
                                for i, empresa in enumerate(pedido["Empresas"]):
                                    worksheet.write(row, 9 + qt_tamanhos + 1 + i, empresa, f_title)

                                worksheet.write(row, col_total_empresa, "Qt", f_title)
                                worksheet.write(row, col_total_empresa + 1, "QtTot", f_title)
                                worksheet.write(row, col_total_empresa + 2, "VlrTot", f_title)

                                worksheet.write(row, col_metadata, produto["CodigoProduto"])
                                row += 1

                                def write_grade(row, grade):
                                    worksheet.write(row, qt_col_inicial, grade["NomeGrade"], f_unlocked)
                                    j = -1
                                    if grade["TamanhoQtdeUn"]:
                                        for j, qtd in enumerate(grade["TamanhoQtdeUn"].values()):
                                            worksheet.write(row, qt_col_inicial + 1 + j, qtd, f_unlocked)
                                    for j in range(j + 1, qt_tamanhos):
                                        worksheet.write(row, qt_col_inicial + 1 + j, None, f_unlocked)

                                    worksheet.write(
                                        row,
                                        qt_col_inicial + qt_tamanhos + 1,
                                        f"=SUM({xl_rowcol_to_cell(row, qt_col_inicial + 1)}:{xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos)})",
                                        f_emphasis,
                                    )
                                    for j, empresa in enumerate(pedido["Empresas"]):
                                        worksheet.write(
                                            row,
                                            qt_col_inicial + qt_tamanhos + 2 + j,
                                            grade["EmpresaQtdeGrades"][empresa]
                                            if grade["EmpresaQtdeGrades"] and empresa in grade["EmpresaQtdeGrades"]
                                            else None,
                                            f_unlocked,
                                        )
                                    worksheet.write(
                                        row,
                                        qt_col_inicial + qt_tamanhos + qt_empresas + 2,
                                        f"={xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos + 1)}*SUM({xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos + 2)}:{xl_rowcol_to_cell(row, qt_col_inicial + qt_tamanhos + qt_empresas + 1)})",
                                        f_emphasis_int,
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

                                worksheet.write(
                                    row,
                                    col_total_empresa + 1,
                                    f"=SUM({xl_rowcol_to_cell(row, col_total_empresa)}:{xl_rowcol_to_cell(row + add_row - 1, col_total_empresa)})",
                                    f_emphasis_int,
                                )
                                worksheet.write(
                                    row,
                                    col_total_empresa + 2,
                                    f"={xl_rowcol_to_cell(row, col_total_empresa + 1)}*{cell_custo}",
                                    f_emphasis_decimal,
                                )

                                row += add_row

        worksheet.set_column(
            qt_col_inicial + 1,
            qt_col_inicial + qt_tamanhos + 2 + qt_empresas,
            4,
        )

        col_qt_total_linha = qt_col_inicial + qt_tamanhos + qt_empresas + 2
        worksheet.set_column(col_qt_total_linha, col_qt_total_linha, None, None, {"hidden": True})

        cols_metadata = xl_col_to_name(col_metadata) + ":" + xl_col_to_name(col_metadata + qt_tamanhos + 1)
        worksheet.set_column(cols_metadata, None, None, {"hidden": True})

        worksheet.protect()

    build_sheet()
    workbook.close()

    return workbook
