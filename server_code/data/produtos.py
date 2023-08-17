import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
from ..data import cached_query, delete_expired_cache
from ..tagone.produtos import TagoneProdutosClient
from ..utils.exceptions import NotFoundException

@anvil.server.callable
def get_produtos_atributos(force_reload: bool = False):
    client = TagoneProdutosClient()
    print(f'now: {datetime.now()}')
    delete_expired_cache()
    cache_prefix = 'produtos'
    atributos = ['departamentos', 'classificacoes', 'marcas', 'tamanho_grupos', 'grupos']
    data = {atributo: cached_query(client, atributo, cache_prefix, force_reload) for atributo in atributos}
    data['grupos'] = [{
        'CodigoGrupo': i['CodigoGrupo'],
        'NomeGrupo': i['NomeGrupo'],
    } for i in data['grupos']]
    return data

@anvil.server.callable
def get_produtos_modelos_materiais(codigo_grupo: int, force_reload: bool = False):
    client = TagoneProdutosClient()
    cache_prefix = 'produtos'
    atributo = 'grupos'
    data = cached_query(client, atributo, cache_prefix, force_reload)
    grupo = [i for i in data if i['CodigoGrupo'] == codigo_grupo]
    if not len(grupo):
        raise NotFoundException()

    modelos = [{
        'CodigoModelo': i['Modelo']['CodigoModelo'],
        'NomeModelo': i['Modelo']['NomeModelo'],
    } for i in grupo[0]['ModeloGrupo'] if i['Modelo']['Situacao']]

    materiais = [{
        'CodigoMaterial': i['Material']['CodigoMaterial'],
        'NomeMaterial': i['Material']['NomeMaterial'],
    } for i in grupo[0]['MaterialGrupo'] if i['Material']['Situacao']]

    return {
        'modelos': modelos,
        'materiais': materiais,
    }

@anvil.server.callable
def get_pedido(codigo_pedido: int):
    client = TagoneProdutosClient()
    return client.get_pedido(codigo_pedido)