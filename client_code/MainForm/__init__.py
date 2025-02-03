from ._anvil_designer import MainFormTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from anvil_extras import routing

from .HomeForm import HomeForm
from .ErrorForm import ErrorForm
from .TestForm import TestForm
from .Users.ListForm import ListForm
from .Users.EditForm import EditForm
from ..Fornecedor.ListForm import ListForm as FornecedorListForm
from ..Fornecedor.EditForm import EditForm as FornecedorEditForm
from ..Produtos.ListForm import ListForm as ProdutoListForm
from ..Produtos.PreCadastroForm import PreCadastroForm as ProdutoPreCadastroForm
from ..Produtos.MergeProdutosForm import MergeProdutosForm
from ..Pedidos.ArquivoPedidoForm import ArquivoPedidoForm
from .LoginDialog import LoginDialog
from ..Globals import consts
from ..Globals.auth import has_role
from ..Globals.exceptions import (
    NotLoggedInException,
    ApiException,
    AuthenticationFailed,
)
from ..utils.local_cache import refresh_fn


def error_handler(err):
    if type(err) == anvil.server.SessionExpiredError:
        alert(
            "Sua sessão expirou. Por favor recarregue a página para continuar.",
            title="Sessão expirada",
            buttons=[("Recarregar página", None)],
            dismissible=False,
        )
        try:
            anvil.server.reset_session()
        except:
            anvil.js.call_js("refreshSession")
    else:
        alert(err.args[0], title="Erro")


set_default_error_handling(error_handler)


@routing.main_router
class MainForm(MainFormTemplate):
    def __init__(self, **properties):
        anvil.server.call("init_db")

        self.user = anvil.users.get_user(allow_remembered=True)
        while not self.user:
            self.open_login_dialog()

        self.init_components(**properties)
        self.links = [self.link_fornecedores]

        self.link_home.tag.url_hash = consts.home_page

        self.link_fornecedores.visible = has_role("fornecedores.read", self.user)
        self.link_fornecedores.tag.url_hash = consts.fornecedor_list

        self.link_produtos.visible = has_role("produtos.read", self.user)
        self.link_produtos.tag.url_hash = consts.produto_list

        self.link_arquivo_pedido.visible = has_role("arquivo_pedido.read", self.user)
        self.link_arquivo_pedido.tag.url_hash = consts.pedido_arquivo_form

        self.link_mesclar_produtos.visible = has_role("produtos.merge", self.user)
        self.link_mesclar_produtos.tag.url_hash = consts.produto_merge

        self.link_precadastro.visible = has_role("produtos.write", self.user)
        self.link_precadastro.tag.url_hash = consts.produto_pre

        self.link_tests.visible = has_role("tests.run", self.user)
        self.link_tests.tag.url_hash = consts.run_tests

        self.link_usuarios.visible = has_role("users.read", self.user)
        self.link_usuarios.tag.url_hash = consts.user_list

    def form_show(self, **event_args):
        pass

    def nav_link_click(self, **event_args):
        url_hash = event_args["sender"].tag.url_hash
        routing.launch()
        routing.set_url_hash(url_hash, load_from_cache=False)
        # open_form('MainForm')

    def btn_refresh_click(self, **event_args):
        [refresh_fn[k](force=True) for k in refresh_fn.keys()]
        routing.reload_page()

    def btn_logout_click(self, **event_args):
        anvil.server.call("do_logout")
        routing.reload_page(True)

    def open_login_dialog(self, **event_args):
        """Log in by popping up the custom LoginDialog"""
        d = LoginDialog()

        while True:
            choice = alert(
                d,
                title="Login TagOne",
                dismissible=False,
                buttons=[("Login", "login", "primary")],
            )

            if choice == "login":
                try:
                    result = anvil.server.call(
                        "do_login_with_tagone",
                        username=d.username_box.text,
                        password=d.password_box.text,
                    )
                    self.user = anvil.users.get_user(allow_remembered=True)
                    d.username_box.text = ""
                    d.password_box.text = ""
                    d.close_alert()
                    return
                except (AuthenticationFailed, NotLoggedInException) as e:
                    d.login_err_lbl.text = str(e.args[0])
                    d.login_err_lbl.visible = True
                except ApiException as e:
                    print(e.__class__.__name__, e.args[0])
                    print(type(e))
                    d.login_err_lbl.text = str(e.args[0])
                    d.login_err_lbl.visible = True


routing.logger.debug = True  # Toggle this setting for logging print statements
routing.clear_cache()
routing.launch()
