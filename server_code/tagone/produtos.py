import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
from ..tagone import TagoneClient
from ..utils.exceptions import NotFoundException

class TagoneProdutosClient(TagoneClient):
    def get_departamentos(self):
        url = f'{self.BASE_URL}/Departamento'
        url += '?$select=CodigoDepartamento,NomeDepartamento'
        url += '&$filter=Situacao eq true'
        url += '&$orderby=NomeDepartamento'
        resp = self.session.get(url)
        return resp.json()['value']

    def get_classificacoes(self):
        url = f'{self.BASE_URL}/Classificacao'
        url += '?$select=CodigoClassificacao,NomeClassificacao'
        url += '&$filter=Situacao eq true'
        url += '&$orderby=NomeClassificacao'
        resp = self.session.get(url)
        return resp.json()['value']

    def get_marcas(self):
        url = f'{self.BASE_URL}/Marca'
        '?$select=CodigoMarca,NomeMarca'
        '&$filter=Situacao eq true'
        '&$orderby=NomeMarca'
        resp = self.session.get(url)
        return resp.json()['value']

    def get_tamanho_grupos(self):
        url = f'{self.BASE_URL}/ProdutoTamanhoGrupo'
        url += '?$expand=ProdutoTamanho($select=CodigoProdutoTamanho,NomeProdutoTamanho;$filter=Situacao eq true;$orderby=Ordem asc)'
        url += '&$filter=Situacao eq true'
        url += '&$select=CodigoProdutoTamanhoGrupo,NomeProdutoTamanhoGrupo'
        resp = self.session.get(url)
        return resp.json()['value']
    
    def get_cor_grupos(self):
        url = f'{self.BASE_URL}/ProdutoCorGrupo'
        url += '?$expand=ProdutoCor($select=CodigoProdutoCor,NomeProdutoCor;$filter=Situacao eq true)'
        url += '&$filter=Situacao eq true'
        url += '&$select=CodigoProdutoCorGrupo,NomeProdutoCorGrupo'
        resp = self.session.get(url)
        return resp.json()['value']
        
    def get_grupos(self):
        url = f'{self.BASE_URL}/Grupo'
        url += '?$select=CodigoGrupo,NomeGrupo'
        url += '&$expand=ModeloGrupo($select=Modelo;$expand=Modelo($select=CodigoModelo,NomeModelo,Situacao;$orderby=NomeModelo))'
        url += ',MaterialGrupo($select=Material;$expand=Material($select=CodigoMaterial,NomeMaterial,Situacao;$orderby=NomeMaterial))'
        url += '&$filter=Situacao eq true&$orderby=NomeGrupo'
        resp = self.session.get(url)
        return resp.json()['value']

    def get_modelos(self, codigo_grupo):
        url = f'{self.BASE_URL}/Modelo'
        url += '?$select=NomeModelo,CodigoModelo'
        url += '&$filter=Situacao eq true and ModeloGrupo/any(d:d/CodigoGrupo eq {codigo_grupo})'
        url += '&$orderby=NomeModelo'
        resp = self.session.get(url)
        return resp.json()['value']

    def get_materiais(self, codigo_grupo):
        url = f'{self.BASE_URL}/Material'
        url += '?$select=NomeMaterial,CodigoMaterial'
        url += '&$filter=Situacao eq true and MaterialGrupo/any(d:d/CodigoGrupo eq {codigo_grupo})'
        url += '&$orderby=NomeMaterial'
        resp = self.session.get(url)
        return resp.json()['value']

    def get_produtos(self, filters):
        url = f'{self.BASE_URL}/Produto'
        url += '?$select=CodigoProduto,NomeProduto,ReferenciaFabricante,Complemento,Unidade,Anotacao,DataCriacao,DataAlteracao,Situacao'
        url += '&$expand=Departamento($select=CodigoDepartamento,NomeDepartamento)'
        url += ',Classificacao($select=CodigoClassificacao,NomeClassificacao)'
        url += ',Grupo($select=CodigoGrupo,NomeGrupo)'
        url += ',Modelo($select=CodigoModelo,NomeModelo)'
        url += ',Material($select=CodigoMaterial,NomeMaterial)'
        url += ',Marca($select=CodigoMarca,NomeMarca)'
        url += ',ProdutoCompra($select=ValorCusto,DataUltimaCompra)'
        url += ',ProdutoPreco($select=ValorVenda,CodigoTabelaPreco;$filter=(CodigoEmpresa eq null) and (Situacao eq true))'
        url += ',ProdutoTamanhoGrupo($select=CodigoProdutoTamanhoGrupo,NomeProdutoTamanhoGrupo)'
        url += ',ProdutoEstoque($select=CodigoProdutoEstoque,NomeProdutoEstoque,ProdutoTamanho,ProdutoCor;$filter=Situacao eq true'
        url += ';$expand=ProdutoTamanho($select=CodigoProdutoTamanho,NomeProdutoTamanho),ProdutoCor($select=CodigoProdutoCor,NomeProdutoCor);$orderby=ProdutoTamanho/Ordem asc)'
        url += ',Referencias($select=ReferenciaProduto;$filter=Situacao eq true)'
        url += ',Anexo($filter=Padrao eq true)'
        url += '&$orderby=CodigoProduto desc'
        url += '&$top=100'
        url += f'&$filter={filters}'
        resp = self.session.get(url)
        return resp.json()['value']

    def get_produto_by_codigo(self, codigo: int):
        url = f'{self.BASE_URL}/Produto({codigo})'
        url += '?$expand=ProdutoAtributoProduto($select=AtributoProduto;$filter=Situacao eq true;$expand=AtributoProduto($select=CodigoAtributoProduto,NomeAtributoProduto,CodigoAtributoProdutoTipo,AtributoProdutoTipo;$expand=AtributoProdutoTipo))'
        url += ',Referencias($select=ReferenciaProduto;$filter=Situacao eq true)'
        url += ',ProdutoEstoque($select=CodigoProdutoEstoque,NomeProdutoEstoque,CodigoProdutoTamanho,CodigoProdutoCor;$filter=Situacao eq true)'
        url += ',ProdutoCompra($select=CodigoProduto,ValorCusto,DataUltimaCompra)'
        url += ',ProdutoPreco($select=ValorVenda,CodigoTabelaPreco,CodigoEmpresa;$filter=(CodigoEmpresa eq null) and (Situacao eq true);$expand=TabelaPreco($select=NomeTabelaPreco,MarkupMinimo,MarkupSugerido))'
        url += ',Anexo($filter=Padrao eq true)'
        resp = self.session.get(url)
        return resp.json()
        
    def get_pedido(self, codigo_pedido):
        # path 1, pedido total consolidado: PedidoProduto -> Produto -> ProdutoEstoque
        # path 2, pedido por empresa: PedidoFilhos -> PedidoProduto -> Produto -> ProdutoEstoque
        codigo_pedido = int(codigo_pedido)
        url = f'{self.BASE_URL}/Pedido'
        url += '?$expand=Pessoa($select=NomePessoa,CpfCnpj)'
        url += ',Comprador($select=NomePessoa)'
        qry_pedido_produto = 'PedidoProduto($select=Quantidade,ValorVenda;$expand=Produto($select=CodigoProduto,NomeCompleto,ReferenciaFabricante),PedidoProdutoEstoque($select=CodigoProdutoEstoque,Quantidade;$expand=ProdutoEstoque($select=CodigoProdutoEstoque,ProdutoTamanho,ProdutoCor;$expand=ProdutoTamanho($select=NomeProdutoTamanho),ProdutoCor($select=NomeProdutoCor))))'
        url += f',{qry_pedido_produto}'
        url += f',PedidoFilhos($select=CodigoPedido,CodigoEmpresa;$expand=Empresa($select=Pessoa;$expand=Pessoa($select=NomePessoa,CpfCnpj)),{qry_pedido_produto})'
        url += '&$select=CodigoPedido,DataPedido,NumeroPedido,DataPrevisao'
        url += f'&$filter=CodigoPedido eq {codigo_pedido}'
        resp = self.session.get(url)
        pedidos = resp.json()['value']
        if not len(pedidos):
            raise NotFoundException()
        return pedidos[0]
        
        
