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
from ..utils import auth 


@anvil.server.callable
def get_url_tagone(url):
    auth.check_user_authorisation()
    client = TagoneClient()
    resp = client.session.get(client.BASE_URL + url)
    try:
        data = resp.json()
    except:
        return resp.text
    return data['value'] if 'value' in data else data
