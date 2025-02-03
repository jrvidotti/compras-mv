import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
import anvil.users
import anvil.server
import io
import pandas as pd
from itertools import chain

try:
    from apps.ComprasMV.client_code.Globals.auth import check_user_authorisation
    from apps.ComprasMV.server_code.tagone.pedidos import TagonePedidosClient
except:
    from ..Globals.auth import check_user_authorisation
    from ..tagone.pedidos import TagonePedidosClient


@anvil.server.callable
def get_pedido_arquivo(codigo_pedido: int, tipo: str):
    check_user_authorisation("pedidos.read")
    if tipo != "master" and tipo != "filhos":
        raise Exception("Tipo deve ser master ou filhos")
    client = TagonePedidosClient()
    pedido_raw = client.get_pedido(codigo_pedido)
    pedido_fitted = fit_pedido(pedido_raw)
    if tipo == "filhos":
        pedido_flatened = flat_pedido_filhos(pedido_fitted)
        sort_by = ["CodigoPedido", "Empresa_Codigo", "Sku_CodigoBarra"]
        if not len(pedido_flatened):
            raise Exception(
                "Não há pedidos filhos para este pedido. O pedido já foi CONFIRMADO?"
            )
    else:
        pedido_flatened = flat_pedido_master(pedido_fitted)
        sort_by = ["CodigoPedido", "Sku_CodigoBarra"]
    df = pd.DataFrame(pedido_flatened, columns=pedido_flatened[0].keys()).sort_values(
        by=sort_by
    )
    content = io.BytesIO()
    df.to_excel(content, index=False)
    content.seek(0, 0)
    return anvil.BlobMedia(
        content=content.read(),
        content_type="application/vnd.ms-excel",
        name=f"pedido-{codigo_pedido}-{tipo}.xlsx",
    )


# reduce complexity of pedido_produto
def fit_pedido_produto(pedido_produto: dict) -> dict:
    return {
        "Produto_Codigo": pedido_produto["Produto"]["CodigoProduto"],
        "Produto_Nome": pedido_produto["Produto"]["NomeCompleto"],
        "Produto_Referencia": pedido_produto["Produto"]["ReferenciaFabricante"],
        "PedidoProdutoEstoque": [
            {
                "CodigoBarra": str(pe["CodigoProdutoEstoque"]).zfill(10),
                "Tamanho": pe["ProdutoEstoque"]["ProdutoTamanho"]["NomeProdutoTamanho"],
                "Cor": (
                    pe["ProdutoEstoque"]["ProdutoCor"]["NomeProdutoCor"]
                    if pe["ProdutoEstoque"]["ProdutoCor"]
                    else None
                ),
                "Qtde": pe["Quantidade"],
            }
            for pe in pedido_produto["PedidoProdutoEstoque"]
        ],
        "Qtde": pedido_produto["Quantidade"],
        "Preco": pedido_produto["ValorVenda"],
    }


# reduce complexity of pedido
def fit_pedido(pedido: dict) -> dict:
    return {
        "CodigoPedido": pedido["CodigoPedido"],
        "DataPedido": pedido["DataPedido"],
        "PedidoFornecedor": pedido["NumeroPedido"],
        "DataPrevisao": pedido["DataPrevisao"],
        "Fornecedor_Nome": pedido["Pessoa"]["NomePessoa"],
        "Fornecedor_Cnpj": pedido["Pessoa"]["CpfCnpj"],
        "Comprador_Nome": pedido["Comprador"]["NomePessoa"],
        "PedidoFilhos": [
            {
                "Codigo": pf["CodigoPedido"],
                "Empresa_Codigo": pf["CodigoEmpresa"],
                "Empresa_Nome": pf["Empresa"]["Pessoa"]["NomePessoa"],
                "Empresa_Cnpj": pf["Empresa"]["Pessoa"]["CpfCnpj"],
                "PedidoProdutos": [
                    fit_pedido_produto(pedido_produto)
                    for pedido_produto in pf["PedidoProduto"]
                ],
            }
            for pf in pedido["PedidoFilhos"]
        ],
        "PedidoProdutos": [
            fit_pedido_produto(pedido_produto)
            for pedido_produto in pedido["PedidoProduto"]
        ],
    }


# flatten pedido by master
def flat_pedido_master(pedido):
    return list(
        chain(
            *[
                [
                    {
                        "CodigoPedido": pedido["CodigoPedido"],
                        "PedidoFornecedor": pedido["PedidoFornecedor"],
                        "DataPedido": str(pedido["DataPedido"])[:10],
                        "DataPrevisao": str(pedido["DataPrevisao"])[:10],
                        "Fornecedor_Nome": pedido["Fornecedor_Nome"],
                        "Fornecedor_Cnpj": pedido["Fornecedor_Cnpj"],
                        "CodPed": f'{str(pedido["DataPrevisao"])[2:7].replace("-","")}/{pedido["CodigoPedido"]}',
                        "Produto_Codigo": ped_prod["Produto_Codigo"],
                        "Produto_Nome": ped_prod["Produto_Nome"],
                        "Produto_Referencia": ped_prod["Produto_Referencia"],
                        "Produto_Preco": ped_prod["Preco"],
                        "Sku_CodigoBarra": ped_prod_est["CodigoBarra"],
                        "Sku_Tamanho": ped_prod_est["Tamanho"],
                        "Sku_Cor": ped_prod_est["Cor"],
                        "Sku_Qtde": ped_prod_est["Qtde"],
                    }
                    for ped_prod_est in ped_prod["PedidoProdutoEstoque"]
                ]
                for ped_prod in pedido["PedidoProdutos"]
            ]
        )
    )


# flatten pedido by children
def flat_pedido_filhos(pedido):
    return list(
        chain(
            *chain(
                *[
                    [
                        [
                            {
                                "CodigoPedido": pedido["CodigoPedido"],
                                "CodigoPedidoFilho": ped_filho["Codigo"],
                                "PedidoFornecedor": pedido["PedidoFornecedor"],
                                "Empresa_Codigo": ped_filho["Empresa_Codigo"],
                                "Empresa_Nome": ped_filho["Empresa_Nome"],
                                "Empresa_Cnpj": ped_filho["Empresa_Cnpj"],
                                "DataPedido": str(pedido["DataPedido"])[:10],
                                "DataPrevisao": str(pedido["DataPrevisao"])[:10],
                                "Fornecedor_Nome": pedido["Fornecedor_Nome"],
                                "Fornecedor_Cnpj": pedido["Fornecedor_Cnpj"],
                                "CodPed": f'{str(pedido["DataPrevisao"])[2:7].replace("-","")}/{pedido["CodigoPedido"]}',
                                "Produto_Codigo": ped_prod["Produto_Codigo"],
                                "Produto_Nome": ped_prod["Produto_Nome"],
                                "Produto_Referencia": ped_prod["Produto_Referencia"],
                                "Produto_Preco": ped_prod["Preco"],
                                "Sku_CodigoBarra": ped_prod_est["CodigoBarra"],
                                "Sku_Tamanho": ped_prod_est["Tamanho"],
                                "Sku_Cor": ped_prod_est["Cor"],
                                "Sku_Qtde": ped_prod_est["Qtde"],
                            }
                            for ped_prod_est in ped_prod["PedidoProdutoEstoque"]
                        ]
                        for ped_prod in ped_filho["PedidoProdutos"]
                    ]
                    for ped_filho in pedido["PedidoFilhos"]
                ]
            )
        )
    )
