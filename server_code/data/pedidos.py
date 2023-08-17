import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
import io
import pandas as pd
import itertools
from ..tagone.produtos import TagoneProdutosClient
from ..utils.exceptions import NotFoundException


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
        "NroPedidoFornecedor": pedido["NumeroPedido"],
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
    return list(itertools.chain(*[
        [
            {
                "CodigoPedido": pedido["CodigoPedido"],
                "DataPedido": pedido["DataPedido"],
                "NroPedidoFornecedor": pedido["NroPedidoFornecedor"],
                "DataPrevisao": pedido["DataPrevisao"],
                "Fornecedor_Nome": pedido["Fornecedor_Nome"],
                "Fornecedor_Cnpj": pedido["Fornecedor_Cnpj"],
                "Comprador_Nome": pedido["Comprador_Nome"],
                "Produto_Codigo": ped_prod["Produto_Codigo"],
                "Produto_Nome": ped_prod["Produto_Nome"],
                "Produto_Referencia": ped_prod["Produto_Referencia"],
                "Produto_Sku_CodigoBarra": ped_prod_est["CodigoBarra"],
                "Produto_Sku_Tamanho": ped_prod_est["Tamanho"],
                "Produto_Sku_Cor": ped_prod_est["Cor"],
                "Produto_Sku_Qtde": ped_prod_est["Qtde"],
                "Produto_Qtde": ped_prod["Qtde"],
                "Produto_Preco": ped_prod["Preco"],
            }
            for ped_prod_est in ped_prod["PedidoProdutoEstoque"]
        ]
        for ped_prod in pedido["PedidoProdutos"]
    ]))


# flatten pedido by children
def flat_pedido_filhos(pedido):
    return list(itertools.chain(*itertools.chain(*[
        [
            [
                {
                    "CodigoPedido": pedido["CodigoPedido"],
                    "DataPedido": pedido["DataPedido"],
                    "NroPedidoFornecedor": pedido["NroPedidoFornecedor"],
                    "DataPrevisao": pedido["DataPrevisao"],
                    "Fornecedor_Nome": pedido["Fornecedor_Nome"],
                    "Fornecedor_Cnpj": pedido["Fornecedor_Cnpj"],
                    "Comprador_Nome": pedido["Comprador_Nome"],
                    "CodigoPedidoFilho": ped_filho["Codigo"],
                    "Empresa_Codigo": ped_filho["Empresa_Codigo"],
                    "Empresa_Nome": ped_filho["Empresa_Nome"],
                    "Empresa_Cnpj": ped_filho["Empresa_Cnpj"],
                    "Produto_Codigo": ped_prod["Produto_Codigo"],
                    "Produto_Nome": ped_prod["Produto_Nome"],
                    "Produto_Referencia": ped_prod["Produto_Referencia"],
                    "Produto_Sku_CodigoBarra": ped_prod_est["CodigoBarra"],
                    "Produto_Sku_Tamanho": ped_prod_est["Tamanho"],
                    "Produto_Sku_Cor": ped_prod_est["Cor"],
                    "Produto_Sku_Qtde": ped_prod_est["Qtde"],
                    "Produto_Qtde": ped_prod["Qtde"],
                    "Produto_Preco": ped_prod["Preco"],
                }
                for ped_prod_est in ped_prod["PedidoProdutoEstoque"]
            ]
            for ped_prod in pedido["PedidoProdutos"]
        ]
        for ped_filho in pedido["PedidoFilhos"]
    ])))


@anvil.server.callable
def get_pedido(codigo_pedido: int, tipo: str):
    if tipo != 'master' and tipo != 'filhos':
        raise Exception('Tipo deve ser master ou filhos')
    client = TagoneProdutosClient()
    pedido_raw = client.get_pedido(codigo_pedido)
    pedido_fitted = fit_pedido(pedido_raw)
    if tipo == 'filhos':
        pedido_flatened = flat_pedido_filhos(pedido_fitted)
    else: 
        pedido_flatened = flat_pedido_master(pedido_fitted)
    df = pd.DataFrame(pedido_flatened, columns=pedido_flatened[0].keys())
    content = io.BytesIO()
    df.to_excel(content, index=False)
    content.seek(0, 0)
    return anvil.BlobMedia(content=content.read(), 
                           content_type="application/vnd.ms-excel", 
                           name=f"pedido-{codigo_pedido}-{tipo}")
    