import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from ..tagone import TagoneClient
from anvil_extras.non_blocking import call_async

class TagoneProdutosClient(TagoneClient):
    def get_departamentos(self):
        url = f'{self.BASE_URL}/Departamento?$select=CodigoDepartamento,NomeDepartamento&$filter=Situacao eq true&$orderby=NomeDepartamento'
        resp = self.session.get(url)
        return resp.json()

    def get_classificacoes(self):
        url = f'{self.BASE_URL}/Classificacao?$select=CodigoClassificacao,NomeClassificacao&$filter=Situacao eq true&$orderby=NomeClassificacao'
        resp = self.session.get(url)
        return resp.json()

    def get_marcas(self):
        url = f'{self.BASE_URL}/Marca?$select=CodigoMarca,NomeMarca&$filter=Situacao eq true&$orderby=NomeMarca'
        resp = self.session.get(url)
        return resp.json()

    def get_tamanho_grupos(self):
        url = f'{self.BASE_URL}/ProdutoTamanhoGrupo?$expand=ProdutoTamanho($select=CodigoProdutoTamanho,NomeProdutoTamanho;$filter=Situacao eq true;$orderby=Ordem asc)&$filter=Situacao eq true&$select=CodigoProdutoTamanhoGrupo,NomeProdutoTamanhoGrupo'
        resp = self.session.get(url)
        return resp.json()
        
    def get_grupos(self):
        url = f'{self.BASE_URL}/Grupo?$select=CodigoGrupo,NomeGrupo&$filter=Situacao eq true&$orderby=NomeGrupo'
        resp = self.session.get(url)
        return resp.json()

    def get_modelos(self, codigo_grupo):
        url = f'{self.BASE_URL}/Modelo?$select=NomeModelo,CodigoModelo&$filter=Situacao eq true and ModeloGrupo/any(d:d/CodigoGrupo eq {codigo_grupo})&$orderby=NomeModelo'
        resp = self.session.get(url)
        return resp.json()

    def get_materiais(self, codigo_grupo):
        url = f'{self.BASE_URL}/Material?$select=NomeMaterial,CodigoMaterial&$filter=Situacao eq true and MaterialGrupo/any(d:d/CodigoGrupo eq {codigo_grupo})&$orderby=NomeMaterial'
        resp = self.session.get(url)
        return resp.json()


    def get_produtos(self, filters):
        url = f'{self.BASE_URL}/Produto?$select=CodigoProduto,NomeProduto,ReferenciaFabricante,Complemento,Unidade,Anotacao,DataCriacao,DataAlteracao,Situacao&$expand=Departamento($select=CodigoDepartamento,NomeDepartamento),Classificacao($select=CodigoClassificacao,NomeClassificacao),Grupo($select=CodigoGrupo,NomeGrupo),Modelo($select=CodigoModelo,NomeModelo),Material($select=CodigoMaterial,NomeMaterial),Marca($select=CodigoMarca,NomeMarca),ProdutoCompra($select=ValorCusto,DataUltimaCompra),ProdutoPreco($select=ValorVenda,CodigoTabelaPreco;$filter=(CodigoEmpresa eq null) and (Situacao eq true)),ProdutoTamanhoGrupo($select=CodigoProdutoTamanhoGrupo,NomeProdutoTamanhoGrupo),ProdutoEstoque($select=CodigoProdutoEstoque,NomeProdutoEstoque,CodigoProdutoTamanho,CodigoProdutoCor;$filter=Situacao eq true and CodigoProdutoCor eq null),Referencias($select=ReferenciaProduto;$filter=Situacao eq true),Anexo($filter=Padrao eq true)&$orderby=CodigoProduto desc&$top=100&$filter=Situacao eq true{filters}'
        resp = self.session.get(url)
        return resp.json()


@anvil.server.callable
def get_departamentos():
    client = TagoneProdutosClient()
    return call_async(client.get_departamentos())
