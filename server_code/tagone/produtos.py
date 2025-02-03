import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta

try:
    from apps.ComprasMV.client_code.Globals.exceptions import NotFoundException
    from apps.ComprasMV.server_code.tagone import TagoneClient
except:
    from ..Globals.exceptions import NotFoundException
    from ..tagone import TagoneClient


class TagoneProdutosClient(TagoneClient):
    base_url = anvil.secrets.get_secret("IMAGE_BASE_URL")

    def get_departamentos(self):
        url = f"{self.BASE_URL}/Departamento"
        url += "?$select=CodigoDepartamento,NomeDepartamento"
        url += "&$filter=Situacao eq true"
        url += "&$orderby=NomeDepartamento"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_classificacoes(self):
        url = f"{self.BASE_URL}/Classificacao"
        url += "?$select=CodigoClassificacao,NomeClassificacao"
        url += "&$filter=Situacao eq true"
        url += "&$orderby=NomeClassificacao"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_marcas(self):
        url = f"{self.BASE_URL}/Marca"
        url += "?$select=CodigoMarca,NomeMarca"
        url += "&$filter=Situacao eq true"
        url += "&$orderby=NomeMarca"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_tamanho_grupos(self):
        url = f"{self.BASE_URL}/ProdutoTamanhoGrupo"
        url += "?$expand=ProdutoTamanho($select=CodigoProdutoTamanho,NomeProdutoTamanho;$filter=Situacao eq true;$orderby=Ordem asc)"
        url += "&$filter=Situacao eq true"
        url += "&$select=CodigoProdutoTamanhoGrupo,NomeProdutoTamanhoGrupo"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_cor_grupos(self):
        url = f"{self.BASE_URL}/ProdutoCorGrupo"
        url += "?$expand=ProdutoCor($select=CodigoProdutoCor,NomeProdutoCor;$filter=Situacao eq true)"
        url += "&$filter=Situacao eq true"
        url += "&$select=CodigoProdutoCorGrupo,NomeProdutoCorGrupo"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_grupos(self):
        url = f"{self.BASE_URL}/Grupo"
        url += "?$select=CodigoGrupo,NomeGrupo"
        url += "&$expand=ModeloGrupo($select=Modelo;$expand=Modelo($select=CodigoModelo,NomeModelo,Situacao;$orderby=NomeModelo))"
        url += ",MaterialGrupo($select=Material;$expand=Material($select=CodigoMaterial,NomeMaterial,Situacao;$orderby=NomeMaterial))"
        url += "&$filter=Situacao eq true&$orderby=NomeGrupo"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_modelos(self, codigo_grupo):
        url = f"{self.BASE_URL}/Modelo"
        url += "?$select=NomeModelo,CodigoModelo"
        url += "&$filter=Situacao eq true and ModeloGrupo/any(d:d/CodigoGrupo eq {codigo_grupo})"
        url += "&$orderby=NomeModelo"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_materiais(self, codigo_grupo):
        url = f"{self.BASE_URL}/Material"
        url += "?$select=NomeMaterial,CodigoMaterial"
        url += "&$filter=Situacao eq true and MaterialGrupo/any(d:d/CodigoGrupo eq {codigo_grupo})"
        url += "&$orderby=NomeMaterial"
        resp = self.session.get(url)
        return resp.json()["value"]

    def get_produtos(
        self,
        filters=None,
        select=None,
        expand=None,
        top=1000,
        order_by="NomeProduto asc",
    ):
        fields = [
            "CodigoProduto",
            "CodigoDepartamento",
            "CodigoClassificacao",
            "CodigoGrupo",
            "CodigoModelo",
            "CodigoMarca",
            "CodigoTributacaoGrupo",
            "CodigoProdutoTamanhoGrupo",
            "CodigoGrupoFornecedor",
            "ReferenciaFabricante",
            "CorFornecedor",
            "Complemento",
            "NomeProduto",
            "Anotacao",
            "UsuarioCriacao",
            "DataCriacao",
            "UsuarioAlteracao",
            "DataAlteracao",
            "Situacao",
            "BitSincronia",
        ]

        expands = {
            "Departamento": "Departamento($select=CodigoDepartamento,NomeDepartamento)",
            "Classificacao": "Classificacao($select=CodigoClassificacao,NomeClassificacao)",
            "Grupo": "Grupo($select=CodigoGrupo,NomeGrupo)",
            "Modelo": "Modelo($select=CodigoModelo,NomeModelo)",
            "Material": "Material($select=CodigoMaterial,NomeMaterial)",
            "Marca": "Marca($select=CodigoMarca,NomeMarca)",
            "ProdutoCompra": "ProdutoCompra($select=ValorCusto,DataUltimaCompra)",
            "ProdutoPreco": "ProdutoPreco($select=ValorVenda,CodigoTabelaPreco;$filter=(CodigoEmpresa eq null) and (Situacao eq true))",
            "ProdutoTamanhoGrupo": "ProdutoTamanhoGrupo($select=CodigoProdutoTamanhoGrupo,NomeProdutoTamanhoGrupo)",
            "Referencias": "Referencias($select=ReferenciaProduto;$filter=Situacao eq true)",
            "Anexo": "Anexo($select=Path,Extensao,Padrao,Observacao,DataCriacao;$orderby=Padrao desc;$filter=Situacao eq true)",
            "ProdutoEstoque": "ProdutoEstoque($select=CodigoProdutoEstoque,NomeProdutoEstoque,ProdutoTamanho,ProdutoCor;$filter=Situacao eq true"
            + ";$expand=ProdutoTamanho($select=CodigoProdutoTamanho,NomeProdutoTamanho,Ordem),ProdutoCor($select=CodigoProdutoCor,NomeProdutoCor);$orderby=ProdutoTamanho/Ordem asc)",
        }

        if not select:
            select = fields

        if isinstance(select, list):
            select = ",".join(select)

        if not isinstance(select, str):
            raise ValueError("select must be a string or a list")

        if not expand:
            expand = list(expands.keys())

        if not isinstance(expand, list):
            raise ValueError("expand must be a list")

        url = f"{self.BASE_URL}/Produto"

        if select:
            url += "?$select=" + select
        if len(expand):
            url += "&$expand=" + ",".join([expands[e] for e in expand])
        if order_by:
            url += f"&$orderby={order_by}"
        if top:
            url += f"&$top={top}"
        if filters:
            url += f"&$filter={filters}"

        resp = self.session.get(url)
        produtos = resp.json()["value"]
        for produto in produtos:
            self.fix_anexo(produto)
        return produtos

    def fix_anexo(self, produto):
        for a in produto.get("Anexo", []):
            a["Url"] = self.base_url + a["Path"]
            a["Thumb"] = self.base_url + a["Path"].replace(
                a["Extensao"].lower(), "-thumb" + a["Extensao"].lower()
            )
            del a["Path"]
            del a["Extensao"]
        return produto

    def get_produto_by_codigo(self, codigo: int):
        url = f"{self.BASE_URL}/Produto({codigo})"
        url += "?$expand=ProdutoAtributoProduto($select=AtributoProduto;$filter=Situacao eq true;$expand=AtributoProduto($select=CodigoAtributoProduto,NomeAtributoProduto,CodigoAtributoProdutoTipo,AtributoProdutoTipo;$expand=AtributoProdutoTipo))"
        url += ",Referencias($select=ReferenciaProduto;$filter=Situacao eq true)"
        url += ",ProdutoEstoque($select=CodigoProdutoEstoque,NomeProdutoEstoque,CodigoProdutoTamanho,CodigoProdutoCor;$filter=Situacao eq true)"
        url += ",ProdutoCompra($select=CodigoProduto,ValorCusto,DataUltimaCompra)"
        url += ",ProdutoPreco($select=ValorVenda,CodigoTabelaPreco,CodigoEmpresa;$filter=(CodigoEmpresa eq null) and (Situacao eq true);$expand=TabelaPreco($select=NomeTabelaPreco,MarkupMinimo,MarkupSugerido))"
        url += ",Anexo($select=Path,Extensao,Padrao,Observacao,DataCriacao;$orderby=Padrao desc;$filter=Situacao eq true)"
        resp = self.session.get(url)
        produto = resp.json()
        return self.fix_anexo(produto)
