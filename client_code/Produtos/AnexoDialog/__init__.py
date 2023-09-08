from ._anvil_designer import AnexoDialogTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.js
from anvil.js.window import Uppy


class AnexoDialog(AnexoDialogTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        self.uppy = Uppy.Uppy().use(Uppy.Dashboard, {
            'inline': True,
            'showProgressDetails': True,
            'target': anvil.js.get_dom_node(self),
            'locale': Uppy.locales.pt_BR,
            'autoProceed': True,
            'restrictions': {
                'allowedFileTypes': ['.jpg', '.jpeg', '.png'],
                'minNumberOfFiles': 1,
                'maxNumberOfFiles': 1,
            }
        })     
        
        self.uppy.on('progress', self.progress)
        self.uppy.on('upload-progress', self.upload_progress)
        self.uppy.on('complete', self.complete)
        self.uppy.on('file-added', self.file_added)

    def file_added(self, file, *args):
        print(file)
    
    def progress(self, progress, *args):
        print(progress)
    
    def upload_progress(self, file, progress, *args):
        print(file.id, progress.bytesUploaded, progress.bytesTotal)
    
    def complete(self, result, *args):
        print(result)

    