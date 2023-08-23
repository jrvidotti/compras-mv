import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import io
from itertools import chain
import xlsxwriter
from datetime import date

from ..tagone.pedidos import TagonePedidosClient
from ..utils.exceptions import NotFoundException
from ..utils import auth

@anvil.server.callable
def get_pedido(codigo_pedido: int):
    auth.check_user_authorisation('pedidos.read')
    client = TagonePedidosClient()
    pedido_raw = client.get_pedido_2(codigo_pedido)
    # pedido_fitted = fit_pedido(pedido_raw)
    return pedido_raw


@anvil.server.callable
def export_pedido_xlsx(codigo_pedido, all_attributes: bool = True):
    data = get_pedido(codigo_pedido)
    pedido = map_pedido(data, all_attributes)
    content = io.BytesIO()
    workbook = xlsxwriter.Workbook(content)
    formats = {
        'emphasis': {
            "align": "center",
            "valign": "vcenter",
            "border": 1,
            "bg_color": "#DCE6F1",
            "font_color": "black",
        },
    }
    formats['emphasis_date'] = {**formats['emphasis'], 'num_format': 'dd/mm/yyyy'}
    title = workbook.add_format(
        {
            "align": "center",
            "valign": "vcenter",
            "border": 1,
            "bg_color": "#366092",
            "font_color": "white",
        }
    )
    emphasis = workbook.add_format(formats['emphasis'])
    center = workbook.add_format({"align": "center", "valign": "vcenter", "border": 1})
    border = workbook.add_format({"border": 1})
    emphasis_date = workbook.add_format(formats['emphasis_date'])
    def build_sheet_capa():
        worksheet = workbook.add_worksheet()
        worksheet.set_paper(9)  # A4
        row = 0
        col = 0
        worksheet.write(row + 0, 0, "CodigoPedido", title)
        worksheet.write(row + 0, 1, pedido["CodigoPedido"], emphasis)
        worksheet.write(row + 1, 0, "NumeroPedido", title)
        worksheet.write(row + 1, 1, pedido["NumeroPedido"], emphasis)
        worksheet.write(row + 2, 0, "DataPedido", title)
        worksheet.write(row + 2, 1, date.fromisoformat(pedido["DataPedido"].split('T')[0]) if pedido["DataPedido"] else None, emphasis_date)
        worksheet.write(row + 3, 0, "DataPrevisao", title)
        worksheet.write(row + 3, 1, date.fromisoformat(pedido["DataPrevisao"].split('T')[0]) if pedido["DataPrevisao"] else None, emphasis_date)
        worksheet.write(row + 4, 0, "Comprador", title)
        worksheet.write(row + 4, 1, pedido["Comprador"], emphasis)
        worksheet.write(row + 5, 0, "Fornecedor_Nome", title)
        worksheet.write(row + 5, 1, pedido["Fornecedor_Nome"], emphasis)
        worksheet.write(row + 6, 0, "Fornecedor_Cnpj", title)
        worksheet.write(row + 6, 1, pedido["Fornecedor_Cnpj"], emphasis)
        worksheet.write(row + 7, 0, "DescontoProduto", title)
        worksheet.write(row + 7, 1, pedido["DescontoProduto"], emphasis)
        worksheet.write(row + 8, 0, "DescontoFinanceiro", title)
        worksheet.write(row + 8, 1, pedido["DescontoFinanceiro"], emphasis)
        worksheet.write(row + 9, 0, "Parcelamento", title)
        worksheet.write(row + 9, 1, pedido["Parcelamento"], emphasis)
        worksheet.write(row + 10, 0, "Observacao", title)
        worksheet.write(row + 10, 1, pedido["Observacao"], emphasis)
        worksheet.write(row + 11, 0, "ObservacaoFinanceira", title)
        worksheet.write(row + 11, 1, pedido["ObservacaoFinanceira"], emphasis)
        worksheet.set_column(0, 0, 20)
        worksheet.set_column(1, 1, 40)

    def build_sheet_produtos():
        worksheet = workbook.add_worksheet()
        worksheet.set_paper(9)  # A4
        worksheet.fit_to_pages(1, 0)
        row = 0
        qt_col_inicial = 6
        qt_tamanhos = pedido["QtdeTamanhos"]
        qt_last_col = qt_col_inicial + qt_tamanhos

        for produto in pedido["Produtos"]:
            row_produto = row
            worksheet.write(row + 0, 0, "Produto", title)
            worksheet.merge_range(
                row + 0, 1, row + 0, 3, produto["NomeCompleto"], emphasis
            )
            worksheet.write(row + 1, 0, "Código", title)
            worksheet.write(row + 1, 1, produto["CodigoProduto"], emphasis)
            worksheet.write(row + 1, 2, "Custo", title)
            worksheet.write(row + 1, 3, produto["ValorProduto"], emphasis)
            worksheet.write(row + 0, 4, "Cor", title)
            worksheet.write(row + 0, 5, "Empresa", title)

            # preenche todos os cabeçalhos de tamanhos
            for i in range(qt_col_inicial, qt_last_col):
                worksheet.write(row, i, "", title)

            # preenche os tamanhos do produto
            for i, tamanho in enumerate(produto["Tamanhos"]):
                worksheet.write(
                    row, qt_col_inicial + i, tamanho["NomeProdutoTamanho"], title
                )

            worksheet.write(row, qt_last_col, "Total", title)
            row += 1

            for cor in produto["Cores"]:
                row_cor = row

                if all_attributes:
                    empresas = [
                        {"Empresa": e, "Tamanhos": []} for e in pedido["Empresas"]
                    ]
                    for empresa in cor["Empresas"]:
                        i = pedido["Empresas"].index(empresa["Empresa"])
                        empresas[i]["Tamanhos"] = empresa["Tamanhos"]
                else:
                    empresas = cor["Empresas"]

                for empresa in empresas:
                    worksheet.write(row, 5, empresa["Empresa"], emphasis)

                    # preenche todos os campos com vazio
                    for i in range(qt_col_inicial, qt_last_col):
                        worksheet.write(row, i, "", center)

                    for tamanho in empresa["Tamanhos"]:
                        i = [
                            t["CodigoProdutoTamanho"] for t in produto["Tamanhos"]
                        ].index(tamanho["CodigoProdutoTamanho"])
                        worksheet.write(
                            row, qt_col_inicial + i, tamanho["Qtde"], center
                        )

                    worksheet.write(
                        row,
                        qt_last_col,
                        f"=SUM({n2l(qt_col_inicial)}{row + 1}:{n2l(qt_last_col-1)}{row + 1})",
                        emphasis,
                    )

                    # codigos para utilizar na importação
                    worksheet.write(
                        row,
                        qt_last_col + 1,
                        produto["CodigoProduto"],
                        center,
                    )
                    worksheet.write(
                        row,
                        qt_last_col + 2,
                        cor["CodigoProdutoCor"],
                        center,
                    )
                    for i, tamanho in enumerate(produto["Tamanhos"]):
                        worksheet.write(
                            row,
                            qt_last_col + i + 3,
                            tamanho["CodigoProdutoTamanho"],
                            center,
                        )

                    row += 1

                if all_attributes or cor["Empresas"]:
                    if row_cor == row - 1:
                        worksheet.write(row - 1, 4, cor["Cor"], emphasis)
                    else:
                        worksheet.merge_range(
                            row_cor, 4, row - 1, 4, cor["Cor"], emphasis
                        )
                    # if not cor["Empresas"]:
                    #     row += 1

            if row_produto + 6 > row:
                row = row_produto + 6

            if produto["ImagemUrl"]:
                worksheet.merge_range(
                    row_produto + 2,
                    0,
                    row - 1,
                    1,
                    f'=_xlfn.IMAGE("{produto["ImagemUrl"]}")',
                    center,
                )
            else:
                worksheet.merge_range(row_produto + 2, 0, row - 1, 1, "", center)

            worksheet.merge_range(
                row_produto + 2, 2, row - 1, 3, produto["Anotacao"], center
            )
            row += 1

        # worksheet.autofit()
        worksheet.set_column(0, 0, 10)
        worksheet.set_column(1, 1, 20)
        worksheet.set_column(2, 2, 10)
        worksheet.set_column(3, 3, 20)
        worksheet.set_column(4, 4, 20)
        worksheet.set_column(5, 5, 8)
        worksheet.set_column(qt_col_inicial, qt_last_col - 1, 5)
        worksheet.set_column(qt_last_col, qt_last_col, 6)
        worksheet.set_column(
            qt_last_col + 1,
            qt_last_col + 3 + pedido["QtdeTamanhos"],
            None,
            None,
            {"hidden": True},
        )

    build_sheet_produtos()
    build_sheet_capa()
    workbook.close()

    content.seek(0, 0)
    return anvil.BlobMedia(content=content.read(), 
                           content_type="application/vnd.ms-excel", 
                           name=f"pedido-{codigo_pedido}.xlsx")



def map_pedido(pedido, all_attributes: bool = True):
    def map_produto(pp):
        result = [
            {
                "CodigoProduto": item["Produto"]["CodigoProduto"],
                "NomeCompleto": item["Produto"]["NomeCompleto"],
                "ValorProduto": item["ValorProduto"],
                "Anotacao": item["Produto"]["Anotacao"],
                "ImagemUrl": item["Produto"]["Anexo"][0]["Url"]
                if len(item["Produto"]["Anexo"])
                else None,
                "ImagemThumb": item["Produto"]["Anexo"][0]["Thumb"]
                if len(item["Produto"]["Anexo"])
                else None,
                "Cores": map_cor_pedido(
                    item["PedidoProdutoEstoque"],
                    map_cor(item["Produto"]["ProdutoEstoque"]),
                ),
                "Tamanhos": map_tamanhos(item["Produto"]["ProdutoEstoque"]),
            }
            for item in pp
        ]
        if not all_attributes:
            for produto in result:
                tamanhos_utilizados = []
                for cor in produto["Cores"]:
                    for empresa in cor["Empresas"]:
                        for tamanho in empresa["Tamanhos"]:
                            tamanhos_utilizados.append(tamanho["CodigoProdutoTamanho"])
                tamanhos_utilizados = list(set(tamanhos_utilizados))
                produto["Tamanhos"] = [
                    t
                    for t in produto["Tamanhos"]
                    if t["CodigoProdutoTamanho"] in tamanhos_utilizados
                ]
        return result

    def map_cor_pedido(ppe, cores):
        return [
            {
                "CodigoProdutoCor": cor["CodigoProdutoCor"],
                "Cor": cor["NomeProdutoCor"],
                "Empresas": map_cor_empresa(ppe, cor),
            }
            for cor in cores
        ]

    def map_cor(pe):
        cores = list(
            set(
                [
                    (
                        ppe["CodigoProdutoCor"],
                        ppe["ProdutoCor"]["NomeProdutoCor"]
                        if ppe["ProdutoCor"]
                        else None,
                    )
                    for ppe in pe
                ]
            )
        )
        return [
            {
                "CodigoProdutoCor": c[0],
                "NomeProdutoCor": c[1],
            }
            for c in cores
        ]

    def map_tamanhos(pe):
        tamanhos = list(
            set(
                [
                    (
                        item["CodigoProdutoTamanho"],
                        item["ProdutoTamanho"]["NomeProdutoTamanho"],
                        item["ProdutoTamanho"]["Ordem"],
                    )
                    for item in pe
                ]
            )
        )
        return [
            {
                "CodigoProdutoTamanho": t[0],
                "NomeProdutoTamanho": t[1],
                # "Ordem": t[2],
            }
            for t in sorted(tamanhos, key=lambda x: x[2])
        ]

    def map_cor_empresa(ppe, cor):
        empresas = [
            [ppee["CodigoEmpresa"] for ppee in item["PedidoProdutoEstoqueEmpresa"]]
            for item in ppe
            if item["ProdutoEstoque"]["CodigoProdutoCor"] == cor["CodigoProdutoCor"]
        ]
        empresas = list(sorted(set(chain(*empresas))))
        return [
            {"Empresa": empresa, "Tamanhos": map_cor_empresa_tamanho(ppe, cor, empresa)}
            for empresa in empresas
        ]

    def map_cor_empresa_tamanho(ppe, cor, empresa):
        tamanhos = [
            [
                {
                    "CodigoProdutoTamanho": item["ProdutoEstoque"][
                        "CodigoProdutoTamanho"
                    ],
                    "Tamanho": item["ProdutoEstoque"]["ProdutoTamanho"][
                        "NomeProdutoTamanho"
                    ],
                    "CodigoProdutoEstoque": item["ProdutoEstoque"][
                        "CodigoProdutoEstoque"
                    ],
                    "Qtde": ppee["Quantidade"],
                }
                for ppee in item["PedidoProdutoEstoqueEmpresa"]
                if ppee["CodigoEmpresa"] == empresa
            ]
            for item in ppe
            if item["ProdutoEstoque"]["CodigoProdutoCor"] == cor["CodigoProdutoCor"]
        ]
        return list(chain(*tamanhos))

    result = {
        "CodigoPedido": pedido["CodigoPedido"],
        "NumeroPedido": pedido["NumeroPedido"],
        "DataPedido": pedido["DataPedido"],
        "DataPrevisao": pedido["DataPrevisao"],
        "Comprador": pedido["Comprador"]["NomePessoa"],
        "Fornecedor_Nome": pedido["Pessoa"]["NomePessoa"],
        "Fornecedor_Cnpj": pedido["Pessoa"]["CpfCnpj"],
        "DescontoProduto": pedido["DescontoProduto"],
        "DescontoFinanceiro": pedido["DescontoFinanceiro"],
        "Parcelamento": pedido["Parcelamento"],
        "Observacao": pedido["Observacao"],
        "ObservacaoFinanceira": pedido["ObservacaoFinanceira"],
        "Produtos": map_produto(pedido["PedidoProduto"]),
        "Empresas": [int(e) for e in pedido["CodigoEmpresas"].split(";")],
    }
    result["QtdeTamanhos"] = max([len(p["Tamanhos"]) for p in result["Produtos"]])

    return result


def n2l(number):
    return chr(number + 65)


def l2n(letter):
    return ord(letter) - 65
