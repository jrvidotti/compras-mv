import anvil.server
from anvil_extras import routing
from ..MainForm import MainForm

routing.logger.debug = True  # Toggle this setting for logging print statements
routing.clear_cache()
routing.launch()
