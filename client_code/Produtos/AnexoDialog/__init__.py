import base64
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
from anvil.js.window import Uppy, FileReader


class AnexoDialog(AnexoDialogTemplate):
    def __init__(self, codigo_produto: int, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)
        self.codigo_produto = codigo_produto
        self.url = None

        self.uppy = Uppy.Uppy()
        self.uppy.use(
            Uppy.Dashboard,
            {
                "inline": True,
                "showProgressDetails": True,
                "target": anvil.js.get_dom_node(self),
                "locale": Uppy.locales.pt_BR,
                "autoProceed": True,
                "restrictions": {
                    "allowedFileTypes": [".jpg", ".jpeg", ".png"],
                    "minNumberOfFiles": 1,
                    "maxNumberOfFiles": 1,
                },
            },
        )
        self.uppy.use(Uppy.ImageEditor, {"target": Uppy.Dashboard})
        self.uppy.on("complete", self.complete)

    @anvil.js.report_exceptions
    def complete(self, result, *args):
        print("complete")
        for file in result["successful"]:
            reader = anvil.js.new(FileReader)
            reader.readAsDataURL(file.data)

            def on_load_end(*args):
                b64_str = reader.result.split(";base64,")[1]
                img_data = base64.b64decode(b64_str.encode())
                content = BlobMedia(file.type, img_data, file.name)

                resp = anvil.server.call(
                    "tagone_upload_anexo",
                    codigo_produto=self.codigo_produto,
                    content=content,
                )
                self.url = resp["Url"]
                self.raise_event("x-close-alert", value=self.url)

            reader.onloadend = on_load_end
