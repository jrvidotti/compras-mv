import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import io
import pandas as pd


@anvil.server.callable
def export_to_excel(data, columns):
    df = pd.DataFrame(data, columns=columns)
    content = io.BytesIO()
    df.to_excel(content, index=False)
    content.seek(0, 0)
    return BlobMedia(content=content.read(), content_type="application/vnd.ms-excel")


@anvil.server.callable
def get_user_prefs():
    user = anvil.users.get_user()
    return app_tables.userprefs.client_writable(User=user)
    