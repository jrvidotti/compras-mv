import anvil.server
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras.storage import local_storage
import json
from datetime import datetime, timedelta
from ..utils import consts

prod_atrib_prefix = 'produtos_atributos'

def refresh_produtos_atributos(force = False):
    if anvil.server.is_app_online():
        key_expire_at = prod_atrib_prefix + '_expire_at'
        expire_at = local_storage.get(key_expire_at)
        print(f'{key_expire_at}: {expire_at}')
        if (not force 
            and expire_at 
            and expire_at > datetime.now() - timedelta(minutes = consts.cache_expiration_minutes)):
            print('refresh_produtos_atributos: cache not expired')
            return
        print('refresh_produtos_atributos: cache expired, refreshing')
        data = anvil.server.call('get_all_produtos_atributos')
        for table_name in data.keys():
            key = prod_atrib_prefix + '__' + table_name
            local_storage.store(key, data[table_name])
        local_storage[key_expire_at] = datetime.now() + timedelta(minutes = consts.cache_expiration_minutes)
        print('refresh_produtos_atributos: refreshed')
    else:
        print('refresh_produtos_atributos: not refreshing, offline mode')

refresh_fn = {
    prod_atrib_prefix: refresh_produtos_atributos
}

def get_cache(prefix, table_name):
    key_expire_at = prefix + '_expire_at'
    key_cache = prefix + '__' + table_name    
    expire_at = local_storage.get(key_expire_at)
    if not (expire_at and expire_at > datetime.now() - timedelta(minutes = consts.cache_expiration_minutes)):
        refresh_fn[prefix](True)
        if key_cache not in local_storage:
            raise Exception(f'Não foi possível ler os itens para "{prefix}__{table_name}"')
    return local_storage.get(key_cache)