import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
from .produtos import TagoneProdutosClient

try:
    from apps.ComprasMV.client_code.Globals.exceptions import NotFoundException
except:
    from ..Globals.exceptions import NotFoundException


class TagonePedidosClient(TagoneProdutosClient):
    # usado por get_pedido_arquivo
    def get_pedido(self, codigo_pedido):
        # path 1, pedido total consolidado: PedidoProduto -> Produto -> ProdutoEstoque
        # path 2, pedido por empresa: PedidoFilhos -> PedidoProduto -> Produto -> ProdutoEstoque
        codigo_pedido = int(codigo_pedido)
        url = f"{self.BASE_URL}/Pedido"
        url += "?$expand=Pessoa($select=NomePessoa,CpfCnpj)"
        url += ",Comprador($select=NomePessoa)"
        qry_pedido_produto = "PedidoProduto($select=Quantidade,ValorVenda;$expand=Produto($select=CodigoProduto,NomeCompleto,ReferenciaFabricante),PedidoProdutoEstoque($select=CodigoProdutoEstoque,Quantidade;$expand=ProdutoEstoque($select=CodigoProdutoEstoque,ProdutoTamanho,ProdutoCor;$expand=ProdutoTamanho($select=NomeProdutoTamanho),ProdutoCor($select=NomeProdutoCor))))"
        url += f",{qry_pedido_produto}"
        url += f",PedidoFilhos($select=CodigoPedido,CodigoEmpresa;$expand=Empresa($select=Pessoa;$expand=Pessoa($select=NomePessoa,CpfCnpj)),{qry_pedido_produto})"
        url += "&$select=CodigoPedido,DataPedido,NumeroPedido,DataPrevisao"
        url += f"&$filter=CodigoPedido eq {codigo_pedido}"
        resp = self.session.get(url)
        pedidos = resp.json()["value"]
        if not len(pedidos):
            raise NotFoundException()
        return pedidos[0]

    # usado por get_pedido
    def get_pedido_2(self, codigo_pedido):
        # path 1, pedido total consolidado: PedidoProduto -> Produto -> ProdutoEstoque
        codigo_pedido = int(codigo_pedido)
        url = f"{self.BASE_URL}/Pedido"
        url += "?$expand=Pessoa($select=NomePessoa,CpfCnpj),Comprador($select=NomePessoa),PedidoProduto($orderby=Produto/Marca/NomeMarca,Produto/Classificacao/NomeClassificacao,Produto/Grupo/NomeGrupo,Produto/ReferenciaFabricante;$select=ValorProduto;$expand=Produto($select=CodigoProduto,NomeCompleto,Anotacao;$expand=Anexo($filter=Padrao eq true),ProdutoEstoque($select=CodigoProdutoEstoque,CodigoProdutoCor,CodigoProdutoTamanho,ProdutoTamanho,ProdutoCor;$filter=Situacao eq true;$expand=ProdutoTamanho($select=NomeProdutoTamanho,Ordem),ProdutoCor($select=NomeProdutoCor))),PedidoProdutoEstoque($select=ProdutoEstoque,PedidoProdutoEstoqueEmpresa;$expand=ProdutoEstoque($select=CodigoProdutoEstoque,CodigoProdutoCor,CodigoProdutoTamanho,ProdutoTamanho,ProdutoCor;$expand=ProdutoTamanho($select=NomeProdutoTamanho,Ordem),ProdutoCor($select=NomeProdutoCor)),PedidoProdutoEstoqueEmpresa($select=CodigoEmpresa,Quantidade)))"
        url += "&$select=CodigoPedido,NumeroPedido,CodigoEmpresas,DataPedido,DataPrevisao,Observacao,ObservacaoFinanceira,DescontoProduto,DescontoFinanceiro,Parcelamento"
        url += f"&$filter=CodigoPedido eq {codigo_pedido}"
        resp = self.session.get(url)
        pedidos = resp.json()["value"]
        if not len(pedidos):
            raise NotFoundException()
        return pedidos[0]
