import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
from ..tagone.produtos import TagoneProdutosClient
from ..utils.exceptions import NotFoundException
from ..utils import auth


@anvil.server.callable
def get_all_produtos_atributos():
    auth.check_user_authorisation('produtos.read')
    client = TagoneProdutosClient()
    print(f'now: {datetime.now()}')
    cache_prefix = 'produtos'
    atributos = ['departamentos', 'classificacoes', 'marcas', 'tamanho_grupos', 'cor_grupos', 'grupos']
    data = {atributo: getattr(client, f'get_{atributo}')() for atributo in atributos}
    return data
    

@anvil.server.callable
def get_produtos(filters: dict):
    auth.check_user_authorisation('produtos.read')
    client = TagoneProdutosClient()
    filterStr = 'Situacao eq true'
    lists = ['CodigoDepartamento', 'CodigoClassificacao', 'CodigoGrupo', 'CodigoModelo', 'CodigoMaterial', 'CodigoMarca']
    for key in [k for k in filters.keys() if k in lists]:
        if len(filters[key]) > 0:
            str_list = ",".join([str(f) for f in filters[key]])
            filterStr += f' and {key} in ({str_list})'
    if 'RefComplemento' in filters and filters['RefComplemento']:
        filterStr += f" and (contains(ReferenciaFabricante,'{filters['RefComplemento']}')"
        filterStr += f" or Referencias/any(ref: contains(ref/ReferenciaProduto,'{filters['RefComplemento']}'))"
        filterStr += f" or (contains(Complemento,'{filters['RefComplemento']}')))"
    if 'MaxDiasProduto' in filters and filters['MaxDiasProduto']:
        max_data = str(datetime.now() - timedelta(days = int(filters['MaxDiasProduto'])))[:10]
        filterStr += f" and (DataCriacao ge {max_data} or ProdutoCompra/DataUltimaCompra ge {max_data})"
    return client.get_produtos(filters=filterStr)

@anvil.server.callable
def get_produto_by_codigo(codigo_produto: int):
    auth.check_user_authorisation('produtos.read')
    if not codigo_produto:
        raise NotFoundException()
    client = TagoneProdutosClient()
    produtos = client.get_produtos(filters=f'CodigoProduto eq {codigo_produto}')
    if not produtos or len(produtos) != 1:
        raise NotFoundException()
    return produtos[0]
    
    
