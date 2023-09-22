from ._anvil_designer import HomeFormTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from anvil_extras import routing
from ...utils import consts
from ...utils.local_cache import refresh_fn
from ...Produtos.AnexoDialog import AnexoDialog


@routing.route("home", title="Compras MV")  # multiple decorators allowed
@routing.route("", title="Compras MV")
class HomeForm(HomeFormTemplate):
    def __init__(self, **properties):
        self.user = anvil.users.get_user()
        self.init_components(**properties)
        self.btn_fornecedor.tag.url_hash = consts.fornecedor_list
        self.btn_produtos.tag.url_hash = consts.produto_list
        self.btn_arquivo_pedido.tag.url_hash = consts.pedido_arquivo_form

    def nav_button_click(self, **event_args):
        url_hash = event_args["sender"].tag.url_hash
        routing.set_url_hash(url_hash, load_from_cache=False)

    def form_show(self, **event_args):
        pass

    def button_1_click(self, **event_args):
        routing.set_url_hash("run_tests", load_from_cache=False)

    def btn_refresh_cache_click(self, **event_args):
        return [refresh_fn[k](force=True) for k in refresh_fn.keys()]

    def button_1_copy_click(self, **event_args):
        routing.set_url_hash(f"{consts.pedido_edit}?codigo=21807", load_from_cache=False)

    def link_1_show(self, **event_args):
        """This method is called when the Link is shown on the screen"""
        pass

    def link_1_click(self, **event_args):
        pass
        app_tables.fornecedores.search(tables.order_by())
        # d = AnexoDialog()
        # choice = alert(
        #     d,
        #     # title="Adicionar Imagem",
        #     dismissible=True,
        #     buttons=None,
        #     role="uppy",
        #     large=True,
        #     # buttons=[("Ok", "ok", "primary"), ("Cancelar", "cancel", "secondary")],
        # )

        # if choice == "ok":
        #     Notification("Adicionando", style="info").show()
