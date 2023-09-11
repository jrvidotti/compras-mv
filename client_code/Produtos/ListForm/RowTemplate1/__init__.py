from ._anvil_designer import RowTemplate1Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import augment, routing
import webbrowser
from anvil_extras.storage import local_storage
from ....utils import consts
from ...AnexoDialog import AnexoDialog


class RowTemplate1(RowTemplate1Template):
    def __init__(self, **properties):
        self.init_components(**properties)
        selecionados = local_storage.get(consts.key_selecionados, {})
        self.check_sel.text = str(self.item["CodigoProduto"])
        self.check_sel.checked = selecionados.get(str(self.item["CodigoProduto"]), False)

    def row_click(self, **event_args):
        # routing.set_url_hash(f"{consts.produto_edit}?codigo={self.item['CodigoProduto']}", load_from_cache=False)
        pass

    def image_produto_mouse_down(self, x, y, button, **event_args):
        if self.item["ImagemUrl"]:
            webbrowser.open(self.item["ImagemUrl"])

    def link_edit_click(self, **event_args):
        print(self.item)

    def btn_edit_click(self, **event_args):
        webbrowser.open(f'{consts.tagone_base_url}/#/produto/{self.item["CodigoProduto"]}')

    def form_show(self, **event_args):
        self.text_produto_1.content = f"""
            <table style="width:100%">
            <tr><th>Departamento:</th><td>{self.item['Departamento']}</td></tr>
            <tr><th>Classificação:</th><td>{self.item['Classificacao']}</td></tr>
            <tr><th>Grupo:</th><td>{self.item['GrupoModeloMaterial']}</td></tr>
            <tr><th>Marca:</th><td>{self.item['Marca']}</td></tr>
            </table>
        """
        self.text_produto_2.content = f"""
            <table style="width:100%">
            <tr><th>Referencia:</th><td>{self.item['Referencia']}</td></tr>
            <tr><th>Complemento:</th><td>{self.item['Complemento']}</td></tr>
            <tr><th>Anotação:</th><td>{self.item['Anotacao']}</td></tr>
            </table>
        """

    def check_sel_change(self, **event_args):
        # checked = event_args['sender'].checked
        # event_args['sender'].checked = checked
        selecionados = local_storage.get(consts.key_selecionados, {})
        selecionados[str(self.item["CodigoProduto"])] = event_args["sender"].checked
        local_storage.store(consts.key_selecionados, selecionados)
        self.parent.parent.parent.update_carrinho()

    def btn_add_image_click(self, **event_args):
        """This method is called when the button is clicked"""
        # self.open_attachment_dialog()

        # def button_1_click(self, **event_args):
        # Display a blank page
        d = AnexoDialog()
        open_form(d)
        # # Display this form again
        # open_form(self.parent)

    def open_attachment_dialog(self, **event_args):
        d = AnexoDialog()

        choice = alert(
            d,
            title="Adicionar Imagem",
            dismissible=True,
            buttons=[("Ok", "ok", "primary"), ("Cancelar", "cancel", "secondary")],
        )

        if choice == "ok":
            Notification("Adicionando", style="info").show()
