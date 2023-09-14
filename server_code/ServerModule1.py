import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
import anvil.users
from anvil.tables import app_tables
import anvil.server


@anvil.server.callable
def get_user_prefs():
    user = anvil.users.get_user()
    return app_tables.userprefs.client_writable(User=user)
