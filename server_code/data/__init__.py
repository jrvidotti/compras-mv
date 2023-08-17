import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, timedelta
from ..utils import consts
from ..tagone import TagoneClient


def delete_expired_cache():
    now = datetime.now()
    expired_cache = app_tables.cache.search(expires_at=q.less_than(now))
    for r in expired_cache:
        print(f'removing expired cache for {r["key"]}')
        r.delete()


def cached_query(client: TagoneClient, key: str, cache_prefix: str = None, force_reload = False):
    now = datetime.now()
    cache_key = (cache_prefix + '-' + key) if cache_prefix else key
    cache_row = app_tables.cache.get(key=cache_key, expires_at=q.greater_than_or_equal_to(now))
    if cache_row and force_reload:
        cache_row.delete()
        cache_row = None
    if cache_row:
        print(f'cached {cache_key}, expires at: {cache_row["expires_at"]}')
        data = cache_row['data']
    else:
        data = getattr(client, f'get_{key}')()
        expires_at = now + timedelta(minutes=consts.cache_expiration_minutes)
        cache_row = app_tables.cache.add_row(key=cache_key, expires_at=expires_at, data=data)
        print(f'caching {cache_key}, expires at: {cache_row["expires_at"]}')        
    return data
    