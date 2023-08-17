from ._anvil_designer import ArquivoPedidoFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import routing
from ...utils import consts
from ...utils.exceptions import NotAuthorisedException, NotLoggedInException, NotFoundException


@routing.route(consts.pedido_arquivo_form, title=f"Gerar arquivo de pedido | {consts.app_name}")
class ArquivoPedidoForm(ArquivoPedidoFormTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)

    def btn_gerar_arquivo_click(self, **event_args):
        try:
            pedido = anvil.server.call('get_pedido', codigo_pedido=int(self.inp_codigo_pedido.text))
            result = anvil.server.call("export_to_excel", data=0, columns=0)
            anvil.media.download(result)
        except NotFoundException:
            self.rich_text_1.content = ''
            Notification('Pedido não encontrado', style="warning").show()
