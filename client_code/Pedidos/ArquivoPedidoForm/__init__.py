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
from ...Globals import consts
from ...Globals.exceptions import (
    NotAuthorisedException,
    NotLoggedInException,
    NotFoundException,
)


@routing.route(
    consts.pedido_arquivo_form, title=f"Gerar arquivo de pedido | {consts.app_name}"
)
class ArquivoPedidoForm(ArquivoPedidoFormTemplate):
    def __init__(self, **properties):
        self.init_components(**properties)
        self.btn_gerar_arquivo_master.tag.tipo = "master"
        self.btn_gerar_arquivo_filhos.tag.tipo = "filhos"
        self.get_tasks()

    def btn_gerar_arquivo_click(self, **event_args):
        try:
            result = anvil.server.call(
                "get_pedido_arquivo",
                codigo_pedido=int(self.inp_codigo_pedido.text),
                tipo=event_args["sender"].tag.tipo,
            )
            anvil.media.download(result)
        except NotFoundException:
            Notification("Pedido não encontrado", style="warning").show()

    def btn_exportar_pedido_click(self, **event_args):
        try:
            codigo_pedido = int(self.inp_codigo_pedido.text)
        except:
            raise Exception("Código do pedido inválido")

        try:
            result = anvil.server.call(
                "export_pedido_distribuicao", codigo_pedido=codigo_pedido
            )
            anvil.media.download(result)
        except NotFoundException:
            Notification("Pedido não encontrado", style="warning").show()

    def file_loader_1_change(self, file, **event_args):
        pass

    def btn_exportar_pedido_por_empresa_click(self, **event_args):
        anvil.server.call("open_test_sheet")
        # try:
        #     result = anvil.server.call('export_pedido_distribuicao',
        #                                codigo_pedido=int(self.inp_codigo_pedido.text))
        #     anvil.media.download(result)
        # except NotFoundException:
        #     Notification('Pedido não encontrado', style="warning").show()

    def file_loader_obs_change(self, file, **event_args):
        if len(self.file_loader_obs.files):
            arquivo = self.file_loader_obs.files[0]
            anvil.server.call(
                "import_pedido_distribuicao_obs",
                arquivo=arquivo,
                qtd_zero=self.check_qtd_zero.checked,
            )
            self.get_tasks()
            event_args["sender"].clear()
            self.refresh_data_bindings()

    def get_tasks(self):
        self.repeating_panel_1.items = anvil.server.call("get_user_pedidos_info")

    def button_atualizar_click(self, **event_args):
        self.get_tasks()
