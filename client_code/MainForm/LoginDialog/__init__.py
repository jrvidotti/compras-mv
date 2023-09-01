from ._anvil_designer import LoginDialogTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class LoginDialog(LoginDialogTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)
    
    def focus_password(self, **kws):
        """Focus on the password box."""
        self.password_box.focus()
    
    def close_alert(self, **kws):
        """Close any alert we might be in with 'login' value."""
        self.raise_event('x-close-alert', value='login')

    def password_box_pressed_enter(self, **event_args):
        """This method is called when the user presses Enter in this text box"""
        self.raise_event('x-close-alert', value='login')

